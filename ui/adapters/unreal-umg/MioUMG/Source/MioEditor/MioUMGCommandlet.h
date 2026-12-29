#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "MioUMGCommandlet.generated.h"

UCLASS()
class UMioUMGCommandlet : public UCommandlet
{
    GENERATED_BODY()
  public:
    UMioUMGCommandlet();
    virtual int32 Main(const FString &Params) override;
};
