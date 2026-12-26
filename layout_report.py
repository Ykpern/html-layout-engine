"""Analyze a parsed HTML tree, calculate tag distribution, depth and text content, and detect duplicate element IDs."""
from collections import Counter
from markup_parser import parse

def base_run(data):
    tree = parse(data['html'])
    tags = Counter()
    ids = Counter()
    content = []
    depth = 0

    def visit(node, level):
        nonlocal depth
        if isinstance(node, str):
            content.append(node.strip())
            return
        tags[node['tag']] += 1
        depth = max(depth, level)
        id = node.get('attrs', {}).get('id')
        if id:
            ids[id] += 1
        for child in node['children']:
            visit(child, level + 1)
    visit(tree, 0)
    tags.pop('root', None)
    return {'tags': dict(tags), 'max_depth': depth, 'text': ' '.join(content), 'duplicate_ids': sorted((k for k, n in ids.items() if n > 1)), 'node_count': sum(tags.values())}


from dom_outline import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
