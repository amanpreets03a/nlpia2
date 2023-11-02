""" Python sed(pattern, replace, src, dest) function and equivalent command line script

Most of this code provided by https://stackoverflow.com/a/59143108/623735
"""
import re
import shutil
from tempfile import mkstemp
import sys
from pathlib import Path


def sed(pattern, replace, source, dest=None, count=0):
    """Reads a source file and writes the destination file.

    In each line, replaces pattern with replace a maximum of count times.

    Args:
      pattern (str): pattern to match (can be re.pattern)
      replace (str): replacement str
      source  (str): input filename
      count (int): number of occurrences to replace (per line)
      dest (str): destination filepath, if None then the source will be over written.
    """
    if not isinstance(source, (str, Path)):
        dest_path = None
        if dest:
            dest_path = dest.pop(0)
        for s in source:
            return sed(pattern, replace, s, dest=dest_path, count=count)
    fin = open(source, 'r')
    num_replaced = count

    # FIXME: use with open(source), open(mkstemp(), 'w') as fin, fout:
    if dest:
        fout = open(dest, 'w')
    else:
        fd, name = mkstemp()
        fout = open(name, 'w')

    for line in fin:
        out = re.sub(pattern, replace, line)
        fout.write(out)

        if out != line:
            num_replaced += 1
        if count and num_replaced > count:
            break
    try:
        fout.writelines(fin.readlines())
    except Exception as E:
        raise E

    fin.close()
    fout.close()

    if not dest:
        dest = source
        shutil.move(name, dest)


def coerce_to_types(value, coercers=(float, int)):
    for coerce in coercers:
        try:
            value = coerce(value)
        except (ValueError, TypeError):
            pass
    return value


def parse_argv(argv=sys.argv):
    argv = argv[1:]
    kwargs = {}
    args = []
    k = None
    for i, arg in enumerate(argv):
        if k:
            kwargs[k] = coerce_to_types(arg)
            k = None
            continue
        # arg = argv.pop()  # pops from end
        match = re.match(r'--([\w]+)[=]{1,2}(.+)', arg)
        if match:
            if k:
                raise(RuntimeWarning(f"No value found for named argument '--{k}'"))
            k, v = match.groups()

            kwargs[k] = v
            k = None
            continue
        match = re.match(r'--([\w]+)', arg)
        if match:
            k = match.groups()[0]
            continue
        args.append(arg)
    return args, kwargs


if __name__ == '__main__':
    args, kwargs = parse_argv()
    return_value = sed(*args, **kwargs)
    print(return_value)
