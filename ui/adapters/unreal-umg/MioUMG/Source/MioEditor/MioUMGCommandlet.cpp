#include "MioUMGCommandlet.h"
#include "Blueprint/UserWidget.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Components/TextBlock.h"
#include "Components/ProgressBar.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
#include "ImageCore.h"
#include "WidgetBlueprint.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "UObject/SavePackage.h"
#include "UObject/Package.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, MioEditor)
using FRow = TSharedPtr<FJsonObject>;
namespace
{
FString Opt(FRow R, const TCHAR *Key, FString Default = TEXT(""))
{
    R->TryGetStringField(Key, Default);
    return Default;
}
FVector2D Pair(FRow R, const TCHAR *Key, int32 Index = 0)
{
    const auto &A = R->GetArrayField(Key);
    return {A[Index]->AsNumber(), A[Index + 1]->AsNumber()};
}
FLinearColor Tint(FRow R)
{
    return FLinearColor::FromSRGBColor(FColor::FromHex(Opt(R, TEXT("color"), TEXT("FFFFFF"))));
}
bool SaveNew(UObject *Asset)
{
    UPackage *Package = Asset->GetOutermost();
    const FString File =
        FPackageName::LongPackageNameToFilename(Package->GetName(), FPackageName::GetAssetPackageExtension());
    if (FPaths::FileExists(File))
        return false;
    FAssetRegistryModule::AssetCreated(Asset);
    Package->MarkPackageDirty();
    FSavePackageArgs Args;
    Args.TopLevelFlags = RF_Public | RF_Standalone;
    return UPackage::SavePackage(Package, Asset, *File, Args);
}
UTexture2D *ImportSprite(FString Target, FString Name, FRow Def, TMap<FString, FImage> &Sheets)
{
    FString Path = TEXT("/Game/MioUI/") + Target + TEXT("_Art/") + Name;
    if (FPackageName::DoesPackageExist(Path))
        return LoadObject<UTexture2D>(nullptr, *(Path + TEXT(".") + Name));
    FString Sheet = Def->GetStringField(TEXT("sheet"));
    if (Sheet.Contains(TEXT("/")) || Sheet.Contains(TEXT("\\")) || Sheet.Contains(TEXT("..")))
        return nullptr;
    FImage &Pixels = Sheets.FindOrAdd(Sheet);
    if (Pixels.RawData.IsEmpty())
    {
        if (!FImageUtils::LoadImage(*(FPaths::ProjectDir() / TEXT("SourceArt") / (Sheet + TEXT(".png"))),
                                    Pixels))
            return nullptr;
        Pixels.ChangeFormat(ERawImageFormat::BGRA8, EGammaSpace::sRGB);
    }
    FVector2D Origin = Pair(Def, TEXT("rect")), Size = Pair(Def, TEXT("rect"), 2);
    int32 X = Origin.X, Y = Origin.Y, W = Size.X, H = Size.Y;
    if (X < 0 || Y < 0 || W <= 0 || H <= 0 || X + W > Pixels.SizeX || Y + H > Pixels.SizeY)
        return nullptr;
    TArray<uint8> Art;
    Art.SetNumUninitialized(W * H * 4);
    for (int32 Line = 0; Line < H; Line++)
        FMemory::Memcpy(Art.GetData() + Line * W * 4,
                        Pixels.RawData.GetData() + ((Line + Y) * Pixels.SizeX + X) * 4, W * 4);
    UTexture2D *T =
        NewObject<UTexture2D>(CreatePackage(*Path), *Name, RF_Public | RF_Standalone | RF_Transactional);
    T->Source.Init(W, H, 1, 1, TSF_BGRA8, Art.GetData());
    T->SRGB = true;
    T->CompressionSettings = TC_EditorIcon;
    T->LODGroup = TEXTUREGROUP_UI;
    T->MipGenSettings = TMGS_NoMipmaps;
    T->NeverStream = true;
    T->PostEditChange();
    return SaveNew(T) ? T : nullptr;
}
template <class T> T *Make(UWidgetBlueprint *BP, FName Id)
{
    T *Widget = BP->WidgetTree->ConstructWidget<T>(T::StaticClass(), Id);
    BP->OnVariableAdded(Id);
    return Widget;
}
UWidgetBlueprint *Build(FRow Plan, FString Path, FString Target)
{
    TMap<FString, FImage> Sheets;
    TMap<FString, UTexture2D *> Sprites;
    for (const auto &It : Plan->GetObjectField(TEXT("sprites"))->Values)
    {
        auto *T = ImportSprite(Target, FString(*It.Key), It.Value->AsObject(), Sheets);
        if (!T)
            return nullptr;
        Sprites.Add(FString(*It.Key), T);
    }
    auto *Base =
        LoadClass<UUserWidget>(nullptr, *Opt(Plan, TEXT("parentClass"), TEXT("/Script/UMG.UserWidget")));
    if (!Base)
        return nullptr;
    auto *BP = Cast<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(
        Base, CreatePackage(*Path), FName(*Target), BPTYPE_Normal, UWidgetBlueprint::StaticClass(),
        UWidgetBlueprintGeneratedClass::StaticClass()));
    if (!BP || !BP->WidgetTree || BP->WidgetTree->RootWidget)
        return nullptr;
    auto *Fit = Make<UScaleBox>(BP, TEXT("Fit"));
    Fit->SetStretch(EStretch::ScaleToFit);
    BP->WidgetTree->RootWidget = Fit;
    auto *Surface = Make<USizeBox>(BP, TEXT("Surface"));
    Surface->SetWidthOverride(Pair(Plan, TEXT("size")).X);
    Surface->SetHeightOverride(Pair(Plan, TEXT("size")).Y);
    Fit->AddChild(Surface);
    auto *Design = Make<UCanvasPanel>(BP, TEXT("Design"));
    Surface->AddChild(Design);
    TMap<FString, UCanvasPanel *> Parents;
    Parents.Add(TEXT("Design"), Design);
    for (auto &V : Plan->GetArrayField(TEXT("nodes")))
    {
        auto R = V->AsObject();
        FString Name = Opt(R, TEXT("name")), Kind = Opt(R, TEXT("kind")), Art = Opt(R, TEXT("asset"));
        auto *Owner = Parents.FindRef(Opt(R, TEXT("owner")));
        if (!Owner || (!Art.IsEmpty() && !Sprites.Contains(Art)))
            return nullptr;
        FName Id(*Name);
        UWidget *Widget = nullptr;
        if (Kind == TEXT("group"))
        {
            auto *Group = Make<UCanvasPanel>(BP, Id);
            Parents.Add(Name, Group);
            Widget = Group;
        }
        else if (Kind == TEXT("image"))
        {
            auto *Image = Make<UImage>(BP, Id);
            if (!Art.IsEmpty())
                Image->SetBrushFromTexture(Sprites[Art]);
            Image->SetColorAndOpacity(Tint(R));
            Widget = Image;
        }
        else if (Kind == TEXT("progress"))
        {
            auto *Bar = Make<UProgressBar>(BP, Id);
            FProgressBarStyle Style;
            Style.BackgroundImage.DrawAs = ESlateBrushDrawType::NoDrawType;
            Style.FillImage.SetResourceObject(Sprites[Art]);
            Style.FillImage.DrawAs = ESlateBrushDrawType::Image;
            Bar->SetWidgetStyle(Style);
            Bar->SetFillColorAndOpacity(FLinearColor::White);
            Bar->SetPercent(R->GetNumberField(TEXT("fraction")));
            Widget = Bar;
        }
        else if (Kind == TEXT("text"))
        {
            auto *Text = Make<UTextBlock>(BP, Id);
            Text->SetText(FText::FromString(Opt(R, TEXT("value"))));
            auto Font = Text->GetFont();
            Font.Size = FMath::RoundToInt(R->GetNumberField(TEXT("size")) * .68);
            Font.TypefaceFontName = TEXT("Regular");
            Text->SetFont(Font);
            Text->SetColorAndOpacity(FSlateColor(Tint(R)));
            auto Align = Opt(R, TEXT("align"));
            Text->SetJustification(Align == TEXT("left")    ? ETextJustify::Left
                                   : Align == TEXT("right") ? ETextJustify::Right
                                                            : ETextJustify::Center);
            Widget = Text;
        }
        else
            return nullptr;
        bool Hidden = false;
        R->TryGetBoolField(TEXT("hidden"), Hidden);
        Widget->bHiddenInDesigner = Hidden;
        Widget->SetVisibility(Hidden ? ESlateVisibility::Hidden : ESlateVisibility::Visible);
        auto *Slot = Owner->AddChildToCanvas(Widget);
        Slot->SetAnchors(FAnchors(0, 0));
        Slot->SetAlignment(FVector2D::ZeroVector);
        Slot->SetPosition(Pair(R, TEXT("local")));
        Slot->SetSize(Pair(R, TEXT("local"), 2));
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status != BS_Error && SaveNew(BP) ? BP : nullptr;
}
} // namespace

UMioUMGCommandlet::UMioUMGCommandlet()
{
    IsClient = false;
    IsServer = false;
    IsEditor = true;
    LogToConsole = true;
}
int32 UMioUMGCommandlet::Main(const FString &Params)
{
    FString Mode, Input, Raw;
    FParse::Value(*Params, TEXT("Mode="), Mode);
    FParse::Value(*Params, TEXT("MioJob="), Input);
    UE_LOG(LogTemp, Display, TEXT("MIO %s | %s | %s"), *Mode, *FEngineVersion::Current().ToString(),
           *FPaths::GetProjectFilePath());
    if (Mode == TEXT("probe"))
        return UWidgetBlueprint::StaticClass() && UCanvasPanel::StaticClass() ? 0 : 1;
    FRow Plan;
    if (!Input.StartsWith(TEXT("WBP_")) || Input.Contains(TEXT("/")) || Input.Contains(TEXT("\\")) || Input.Contains(TEXT("."))) return 2;
    const auto JobFile = FPaths::ProjectSavedDir() / TEXT("MioUI") / (Input + TEXT(".json"));
    if (!FFileHelper::LoadFileToString(Raw, *JobFile) ||
        !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Raw), Plan))
        return 2;
    FString Target = Opt(Plan, TEXT("target")), Path = TEXT("/Game/MioUI/") + Target;
    if (Target != Input || !Target.StartsWith(TEXT("WBP_")) || !FPackageName::IsValidLongPackageName(Path) ||
        Target.Contains(TEXT("/")))
        return 3;
    UWidgetBlueprint *BP = nullptr;
    if (FPackageName::DoesPackageExist(Path))
        BP = LoadObject<UWidgetBlueprint>(nullptr, *(Path + TEXT(".") + Target));
    else if (Mode == TEXT("apply"))
        BP = Build(Plan, Path, Target);
    if (!BP || !BP->GeneratedClass || !BP->WidgetTree)
        return 4;
    TArray<TSharedPtr<FJsonValue>> Report;
    double Error = 0;
    for (auto &V : Plan->GetArrayField(TEXT("nodes")))
    {
        FRow R = V->AsObject();
        FString Name = Opt(R, TEXT("name"));
        auto *W = BP->WidgetTree->FindWidget(FName(*Name));
        if (!W || !W->GetParent() || W->GetParent()->GetName() != Opt(R, TEXT("owner")))
        {
            UE_LOG(LogTemp, Error, TEXT("Missing %s or incorrect parent"), *Name);
            return 5;
        }
        auto *S = Cast<UCanvasPanelSlot>(W->Slot);
        if (!S)
            return 6;
        FVector2D P = S->GetPosition(), Size = S->GetSize();
        for (UWidget *Parent = W->GetParent(); Parent && Parent->GetName() != TEXT("Design");
             Parent = Parent->GetParent())
        {
            auto *OuterSlot = Cast<UCanvasPanelSlot>(Parent->Slot);
            if (!OuterSlot)
                return 7;
            P += OuterSlot->GetPosition();
        }
        Error = FMath::Max(Error, (P - Pair(R, TEXT("box"))).GetAbsMax());
        Error = FMath::Max(Error, (P + Size - Pair(R, TEXT("box")) - Pair(R, TEXT("box"), 2)).GetAbsMax());
        FRow Item = MakeShared<FJsonObject>();
        Item->SetStringField(TEXT("id"), W->GetName());
        Item->SetStringField(TEXT("owner"), W->GetParent()->GetName());
        Item->SetStringField(TEXT("type"), W->GetClass()->GetName());
        Item->SetStringField(TEXT("box"), P.ToString() + TEXT(" ") + Size.ToString());
        Item->SetBoolField(TEXT("hidden"), W->GetVisibility() == ESlateVisibility::Hidden);
        if (auto *Img = Cast<UImage>(W))
        {
            auto *Resource = Img->GetBrush().GetResourceObject();
            if (!Opt(R, TEXT("asset")).IsEmpty() && (!Resource || Resource->GetName() != Opt(R, TEXT("asset"))))
                return 8;
            if (Resource)
                Item->SetStringField(TEXT("asset"), Resource->GetPathName());
        }
        if (auto *Text = Cast<UTextBlock>(W))
        {
            Item->SetStringField(TEXT("value"), Text->GetText().ToString());
            if (Text->GetText().ToString() != Opt(R, TEXT("value")))
                return 9;
        }
        Report.Add(MakeShared<FJsonValueObject>(Item));
    }
    if (Mode == TEXT("verify"))
    {
        auto *SlotWidget = BP->WidgetTree->FindWidget(
            FName(*Opt(Plan->GetArrayField(TEXT("nodes")).Last()->AsObject(), TEXT("name"))));
        auto *S = CastChecked<UCanvasPanelSlot>(SlotWidget->Slot);
        auto Original = S->GetLayout();
        auto BeforePos = S->GetPosition(), BeforeSize = S->GetSize();
        S->SetPosition(FVector2D(25, 29));
        S->SetSize(FVector2D(94, 104));
        if (S->GetPosition() != FVector2D(25, 29) || S->GetSize() != FVector2D(94, 104))
            return 10;
        S->SetLayout(Original);
        if (S->GetPosition() != BeforePos || S->GetSize() != BeforeSize)
            return 11;
        UE_LOG(LogTemp, Display, TEXT("MIO slot move resize restore passed (memory only)"));
    }
    FString Json;
    FJsonSerializer::Serialize(Report, TJsonWriterFactory<>::Create(&Json));
    if (!FFileHelper::SaveStringToFile(
            Json, *(FPaths::ProjectSavedDir() / TEXT("MioUI") / (Target + TEXT("-readback.json")))))
        return 12;
    UE_LOG(LogTemp, Display, TEXT("MIO readback %s count=%d max edge error=%f"), *Target, Report.Num(), Error);
    return Error <= 0.1 ? 0 : 13;
}
