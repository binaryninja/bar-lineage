"""Split timed dialogue into readable subtitle cues for the optional English track."""
import json
import re
import sys
import textwrap
from pathlib import Path

def timestamp(seconds):
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

def chunks(text):
    phrases = re.split(r'(?<=[.!?,;—])\s+', text)
    groups = []
    for phrase in phrases:
        if groups and len(groups[-1]) + len(phrase) < 65:
            groups[-1] += ' ' + phrase
        else:
            groups.extend(textwrap.wrap(phrase, 65, break_long_words=False))
    return groups

def captions(lines):
    records = []
    for line in lines:
        clean = re.sub(r'\[[^\]]*\]', '', line['text']).strip()
        groups = chunks(clean)
        words = line.get('words', [])
        word_index = 0
        length = sum(len(group) for group in groups)
        start, end = line['start'], line['end']
        position = start
        for n, group in enumerate(groups):
            next_position = position + (end - start) * len(group) / length
            word_index += len(group.split())
            if n < len(groups) - 1 and word_index < len(words):
                next_position = max(position, min(end, words[word_index]['start']))
            display = f"{line['speaker'].title()}: {group}" if n == 0 else group
            display = '\n'.join(textwrap.wrap(display, 42, break_long_words=False))
            records.append(f'{len(records)+1}\n{timestamp(position)} --> {timestamp(next_position)}\n{display}\n')
            position = next_position
    return '\n'.join(records)

if __name__ == '__main__':
    Path(sys.argv[2]).write_text(captions(json.loads(Path(sys.argv[1]).read_text())['lines']))
