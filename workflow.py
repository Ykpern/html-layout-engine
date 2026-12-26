"""Analyze a parsed HTML tree, calculate tag distribution, depth and text content, and detect duplicate element IDs."""
from collections import Counter
from app import parse

def run(data):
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
