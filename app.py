from html.parser import HTMLParser

class Parser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.root = {'tag': 'root', 'children': []}
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = {'tag': tag, 'attrs': dict(attrs), 'children': []}
        self.stack[-1]['children'].append(node)
        if tag not in {'br', 'img', 'input', 'meta', 'link', 'hr'}:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i]['tag'] == tag:
                self.stack = self.stack[:i]
                break

    def handle_data(self, data):
        if data.strip():
            self.stack[-1]['children'].append(data)

def parse(html):
    p = Parser()
    p.feed(html)
    return p.root
if __name__ == '__main__':
    print(parse('<main><h1>Hello</h1><p>World</p></main>'))
