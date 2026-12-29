"""Unity uGUI adapter. Run from the intended project root. Python 3.9+, stdlib."""
import argparse
import http.client
import json
import math
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent


def validate(req):
    op = req["op"]
    if op not in ("probe", "inspect", "plan", "apply"):
        raise ValueError("Unknown operation")
    fields = {"op"}
    if op != "probe":
        fields.add("root")
        if type(req["root"]) is not int or not req["root"]:
            raise ValueError("Supply the Canvas GameObject ID from probe")
    if op in ("plan", "apply"):
        fields.update(("snapshot", "changes"))
        if not isinstance(req["snapshot"], str) or not req["snapshot"] or not isinstance(req["changes"], list) or not req["changes"]:
            raise ValueError("Missing snapshot or changes")
        for c in req["changes"]:
            add = "parent" in c
            key = "parent" if add else "id"
            if type(c[key]) is not int or not c[key]:
                raise ValueError("Invalid GameObject ID")
            if set(c) - ({"parent", "name", "sprite", "box"} if add else {"id", "box"}):
                raise ValueError("Unexpected change field")
            if add and (not isinstance(c.get("name"), str) or not c["name"].strip() or "/" in c["name"]):
                raise ValueError("Invalid child name")
            if "sprite" in c:
                path = c["sprite"]
                if not path.startswith("Assets/") or ".." in path.split("/") or chr(92) in path:
                    raise ValueError("Use project-relative Assets paths")
            b = c["box"]
            if not isinstance(b, list) or len(b)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in b) or min(b[2:])<=0:
                raise ValueError("Invalid rectangle")
    if set(req)!=fields:
        raise ValueError("Unexpected request fields")


def source(req):
    validate(req)
    core = (HERE/"Overlay.cs").read_text(encoding="utf8")
    payload = '@"' + json.dumps(req,ensure_ascii=False).replace('"','""') + '"'
    return "using Funplay.Editor.Tools.Scripting;\n" + core + """
public class CommandScript : IFunplayCommand {
    public void Execute(ExecutionContext ctx) {
        var request=Newtonsoft.Json.JsonConvert.DeserializeObject<MioOverlay.Request>(""" + payload + """);
        ctx.ReturnValue=MioOverlay.Run(request,ctx.RegisterObjectCreation,ctx.RegisterObjectModification);
    }
}
"""


class Editor:
    def __init__(self, port):
        self.port=port
        if not Path("ProjectSettings/ProjectVersion.txt").is_file():
            raise ValueError("Run from Unity project root")
        state=self.call("get_editor_state")
        context=state["context"]
        if not Path(context["project_path"]).samefile(Path.cwd()):
            raise ValueError("Wrong Unity project")
        if any(state["data"].get(k,True) for k in ("isCompiling","isUpdating")):
            raise ValueError("Editor not ready")
        self.guard=context["expected_context"]
        self.epoch=context["editor_epoch"]

    def call(self, tool, **args):
        conn=http.client.HTTPConnection("127.0.0.1",self.port,timeout=60)
        data=dict(jsonrpc="2.0",id=1,method="tools/call",params=dict(name=tool,arguments=args))
        try:
            conn.request("POST","/mcp",json.dumps(data),{"Content-Type":"application/json"})
            response=json.load(conn.getresponse())
        finally:
            conn.close()
        if "error" in response:
            raise RuntimeError(response["error"])
        reply=json.loads(response["result"]["content"][0]["text"])
        if not reply["success"]:
            raise RuntimeError((reply.get("code"),reply.get("data")))
        return reply

    def execute(self, code):
        result=self.call("execute_code",code=code,skip_refresh=True,wait_seconds=10,expected_context=self.guard)["data"]
        task="execution:"+result["job_id"]
        print(task,file=sys.stderr,flush=True)
        deadline=time.monotonic()+120
        while result["status"] not in ("completed","failed","cancelled","canceled","expired"):
            if time.monotonic()>deadline:
                raise TimeoutError("Inspect "+task+" before any new write")
            time.sleep(max(.15,result.get("task",{}).get("poll_after_ms",0)/1000))
            result=self.call("get_task",task_id=task,wait_seconds=10,after_revision=result["task"]["revision"])["data"]
        if not result["result_success"]:
            raise RuntimeError((task,result.get("error_code"),result.get("output")))
        if "output" not in result:
            parts=[]
            offset=0
            while True:
                page=self.call("get_task",task_id=task,result_format="text",offset=offset,limit=16384)["data"]["result_page"]
                parts.append(page["text"])
                offset=page.get("next_offset")
                if not offset:break
            result["output"]=json.loads("".join(parts))["data"]
        return result["output"]["returnValue"]

    def run(self, request):
        req=dict(request)
        prefix=self.guard+":"+self.epoch+":"
        if "snapshot" in req:
            if not req["snapshot"].startswith(prefix):
                raise ValueError("Stale editor session")
            req["snapshot"]=req["snapshot"][len(prefix):]
        out=self.execute(source(req))
        if "snapshot" in out:
            out["snapshot"]=prefix+out["snapshot"]
        return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",required=True,type=int)
    parser.add_argument("request",help="UTF-8 JSON file, or - for stdin")
    args=parser.parse_args()
    req=json.loads(sys.stdin.buffer.read() if args.request=="-" else Path(args.request).read_bytes())
    validate(req)
    print(json.dumps(Editor(args.port).run(req),ensure_ascii=True))
