"""Streaming HTML tree outline with nesting depth and duplicate IDs."""

from html.parser import HTMLParser

VOID={"img","br","hr","input","meta","link","area","source","wbr"}
class Outline(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack=[]; self.nodes=[]; self.ids=set(); self.duplicates=set()
    def handle_starttag(self,tag,attrs):
        properties=dict(attrs); depth=len(self.stack)
        self.nodes.append({"tag":tag,"depth":depth,"parent":self.stack[-1] if self.stack else None})
        ident=properties.get("id")
        if ident:
            if ident in self.ids: self.duplicates.add(ident)
            self.ids.add(ident)
        if tag not in VOID: self.stack.append(tag)
    def handle_endtag(self,tag):
        if tag in self.stack:
            reverse_index=self.stack[::-1].index(tag)
            del self.stack[len(self.stack)-reverse_index-1:]

def analyze(data):
    parser=Outline(); parser.feed(data["html"]); parser.close()
    return {"nodes":parser.nodes,"max_depth":max((r["depth"] for r in parser.nodes),default=0),
            "duplicate_ids":sorted(parser.duplicates),"unclosed":parser.stack}
