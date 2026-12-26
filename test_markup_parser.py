from markup_parser import parse
t = parse("<div id='x'><b>ok</b></div>")
assert t['children'][0]['attrs'] == {'id': 'x'}
assert t['children'][0]['children'][0]['children'] == ['ok']
print('Parser tests passed')
