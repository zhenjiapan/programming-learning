from stack import ListStack

def is_matched_html(raw):
    s = ListStack()

    void_tags = {
        'area', 'base', 'br', 'col', 'embed',
        'hr', 'img', 'input', 'link', 'meta',
        'param', 'source', 'track', 'wbr'
    }

    j = raw.find('<')

    while j != -1:
        k = raw.find('>', j + 1)

        if k == -1:
            return False

        tag = raw[j + 1:k].strip()

        # Ignore comments and declarations
        if tag.startswith('!') or tag.startswith('?'):
            j = raw.find('<', k + 1)
            continue

        if tag.startswith('/'):
            tag_name = tag[1:].split()[0].lower()

            if s.is_empty():
                return False

            if tag_name != s.pop():
                return False

        else:
            tag_name = tag.split()[0].rstrip('/').lower()

            # Ignore self-closing tags and void elements
            if not tag.endswith('/') and tag_name not in void_tags:
                s.push(tag_name)

        j = raw.find('<', k + 1)

    return s.is_empty()


with open('sai.html', 'r', encoding='utf-8') as f:
    raw = f.read()

print(is_matched_html(raw))