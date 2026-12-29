using System;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

// Editor only. No scene search by name, runtime component or project assembly.
public static class MioOverlay
{
    [Serializable] public class Change
    {
        public int id, parent;
        public string name, sprite;
        public float[] box;
    }
    [Serializable] public class Request
    {
        public string op, snapshot;
        public int root;
        public Change[] changes;
    }
    [Serializable] public class Node
    {
        public int id, parent, sibling;
        public string name, type, sprite, blocked;
        public bool active;
        public float[] box, anchors;
    }
    static void Require(bool ok, string reason)
    {
        if (!ok) throw new InvalidOperationException(reason);
    }
    static string Block(RectTransform r, bool child)
    {
        for (Transform t = r; t; t = t.parent)
        {
            if (t.localRotation != Quaternion.identity || t.localScale.x <= 0 || t.localScale.y <= 0)
                return "unsupported transform";
            if (t.GetComponent<Animator>() || t.GetComponent<Animation>()) return "animated";
        }
        if (!child && (r.drivenByObject || r.GetComponent<ContentSizeFitter>() ||
            r.GetComponent<AspectRatioFitter>())) return "driven";
        var owner = child ? r : r.parent;
        if (owner && owner.GetComponent<LayoutGroup>()) return "layout group";
        if (!r.gameObject.activeInHierarchy) return "inactive";
        return "";
    }
    static float[] Box(RectTransform r, float top)
    {
        var c = new Vector3[4];
        r.GetWorldCorners(c);
        float x=c.Min(v=>v.x), y=c.Max(v=>v.y);
        return new[]{x, top-y, c.Max(v=>v.x)-x, y-c.Min(v=>v.y)};
    }
    static float Error(float[] a, float[] b)
    {
        return Mathf.Max(Mathf.Abs(a[0]-b[0]), Mathf.Abs(a[1]-b[1]),
            Mathf.Abs(a[0]+a[2]-b[0]-b[2]), Mathf.Abs(a[1]+a[3]-b[1]-b[3]));
    }
    static Node Read(RectTransform r, float top)
    {
        var graphic=r.GetComponent<Graphic>();
        var image=graphic as Image;
        return new Node {
            id=r.gameObject.GetInstanceID(), parent=r.parent?r.parent.gameObject.GetInstanceID():0,
            name=r.name, sibling=r.GetSiblingIndex(), active=r.gameObject.activeInHierarchy, box=Box(r,top),
            blocked=Block(r,false), type=graphic?graphic.GetType().Name:"RectTransform",
            sprite=image && image.sprite?AssetDatabase.GetAssetPath(image.sprite):"",
            anchors=new[]{r.anchorMin.x,r.anchorMin.y,r.anchorMax.x,r.anchorMax.y,r.pivot.x,r.pivot.y}
        };
    }
    static void Place(RectTransform r, float[] b, float top)
    {
        var parent=(RectTransform)r.parent;
        Vector2 a,z;
        Require(RectTransformUtility.ScreenPointToLocalPointInRectangle(parent,
            new Vector2(b[0],top-b[1]),null,out a),"projection");
        Require(RectTransformUtility.ScreenPointToLocalPointInRectangle(parent,
            new Vector2(b[0]+b[2],top-b[1]-b[3]),null,out z),"projection");
        r.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal,(z.x-a.x)/r.localScale.x);
        r.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical,(a.y-z.y)/r.localScale.y);
        r.localPosition=new Vector3(Mathf.Lerp(a.x,z.x,r.pivot.x),
            Mathf.Lerp(z.y,a.y,r.pivot.y),r.localPosition.z);
        if (PrefabUtility.IsPartOfPrefabInstance(r))
            PrefabUtility.RecordPrefabInstancePropertyModifications(r);
    }
    public static object Run(Request q, Action<UnityEngine.Object> created, Action<UnityEngine.Object> modified)
    {
        var scene=UnityEngine.SceneManagement.SceneManager.GetActiveScene();
        var canvases=scene.GetRootGameObjects().SelectMany(g=>g.GetComponentsInChildren<Canvas>(true))
            .Where(c=>c.isRootCanvas).ToArray();
        if(q.op=="probe") return new {version=Application.unityVersion, scene=scene.path,
            play=Application.isPlaying, roots=canvases.Select(c=>new {
                id=c.gameObject.GetInstanceID(), name=c.name, mode=c.renderMode.ToString(),
                active=c.isActiveAndEnabled, display=c.targetDisplay}).ToArray()};
        var canvas=canvases.SingleOrDefault(c=>c.gameObject.GetInstanceID()==q.root);
        Require(canvas && canvas.isActiveAndEnabled && canvas.renderMode==RenderMode.ScreenSpaceOverlay &&
            canvas.targetDisplay==0,"active primary overlay root required");
        var view=canvas.pixelRect;
        Require(view.x==0 && view.y==0 && view.width>0 && view.height>0,"invalid viewport");
        var rects=canvas.GetComponentsInChildren<RectTransform>(true);
        var map=rects.ToDictionary(r=>r.gameObject.GetInstanceID());
        var rows=rects.Select(r=>Read(r,view.height)).ToArray();
        var signature=Application.dataPath+"|"+scene.path+"|"+scene.handle+"|"+Application.isPlaying+
            "|"+q.root+"|"+view.width+"|"+view.height+"|"+string.Join("|",rows.Select(v=>JsonUtility.ToJson(v)));
        var token=Hash128.Compute(signature).ToString();
        if(q.op=="inspect")return new {snapshot=token,root=q.root,width=view.width,height=view.height,rows};
        Require(q.snapshot==token,"stale snapshot");
        Require(q.op=="plan" || q.op=="apply","unknown operation");
        Require(q.changes!=null && q.changes.Length>0,"empty batch");
        var keys=new HashSet<string>();
        var sprites=new Dictionary<Change,Sprite>();
        foreach(var c in q.changes)
        {
            Require(c.box!=null && c.box.Length==4 && c.box.All(x=>!float.IsNaN(x)&&!float.IsInfinity(x)) &&
                c.box[2]>0 && c.box[3]>0,"invalid box");
            bool add=c.id==0;
            int id=add?c.parent:c.id;
            Require(id!=0 && map.ContainsKey(id),"unknown ID");
            var r=map[id];
            Require(!EditorUtility.IsPersistent(r) && (add || (id!=q.root && r.parent is RectTransform)),"invalid target");
            var reason=Block(r,add);
            Require(reason=="",reason+" "+id);
            Require(keys.Add(add?"new:"+id+":"+c.name:"edit:"+id),"duplicate target");
            if(add)
            {
                Require(!string.IsNullOrWhiteSpace(c.name) && !c.name.Contains("/") && !r.Find(c.name),"duplicate or invalid name");
                if(!string.IsNullOrEmpty(c.sprite))
                {
                    var assets=AssetDatabase.LoadAllAssetsAtPath(c.sprite).OfType<Sprite>().ToArray();
                    Require(assets.Length==1,"expected one sprite at "+c.sprite);
                    sprites.Add(c,assets[0]);
                }
            }
            else Require(c.parent==0 && string.IsNullOrEmpty(c.name) && string.IsNullOrEmpty(c.sprite),"edit geometry only");
        }
        var before=rows.Where(v=>q.changes.Any(c=>c.id==v.id)).ToArray();
        if(q.op=="plan")return new {snapshot=token,before,changes=q.changes};
        Undo.IncrementCurrentGroup();
        int group=Undo.GetCurrentGroup();
        try
        {
            Undo.SetCurrentGroupName("Mio UI placement");
            var targets=new List<RectTransform>();
            foreach(var c in q.changes)
            {
                if(c.id!=0){targets.Add(map[c.id]); continue;}
                var parent=map[c.parent];
                var obj=new GameObject(c.name,typeof(RectTransform));
                created(obj);
                obj.layer=parent.gameObject.layer;
                Undo.SetTransformParent(obj.transform,parent,"Mio parent");
                var r=(RectTransform)obj.transform;
                r.localScale=Vector3.one;
                r.localRotation=Quaternion.identity;
                r.localPosition=Vector3.zero;
                r.anchorMin=r.anchorMax=r.pivot=Vector2.up;
                if(sprites.ContainsKey(c)){
                    var image=Undo.AddComponent<Image>(obj);
                    image.sprite=sprites[c]; image.raycastTarget=false;
                }
                targets.Add(r);
            }
            var order=Enumerable.Range(0,targets.Count).OrderBy(i=>targets[i].GetComponentsInParent<Transform>(true).Length);
            foreach(int i in order)
            {
                var r=targets[i];
                if(Error(Box(r,view.height),q.changes[i].box)<=.001f) continue;
                modified(r);
                Place(r,q.changes[i].box,view.height);
            }
            Canvas.ForceUpdateCanvases();
            var after=targets.Select(r=>Read(r,view.height)).ToArray();
            for(int i=0;i<after.Length;i++)
                Require(Error(after[i].box,q.changes[i].box)<=1f,"layout rejected change");
            Undo.FlushUndoRecordObjects();
            Undo.CollapseUndoOperations(group);
            return new {before,after};
        }
        catch
        {
            Undo.FlushUndoRecordObjects();
            Undo.RevertAllDownToGroup(group);
            throw;
        }
        finally {Undo.IncrementCurrentGroup();}
    }
}
