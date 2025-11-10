class CistaVecvecPrinter:
    def __init__(self, val):
        self._val = val
        self._typename = str(val.type)
        #self._key_type = val.type.template_argument(0)
        self._value_type = val.type.template_argument(1).template_argument(0)
        self._size = val['bucket_starts_']['used_size_']
        if self._size != 0:
            self._size -= 1

    def __len__(self):
        return self._size

    def to_string(self):
        return f"{self._typename} of size {len(self)}"

    def children(self):
        if str(self._value_type) == 'char':
            yield from self._char_children()
        else:
            yield from self._bucket_children()

    def _char_children(self):
        data = self._val['data_']['el_']
        buckets = self._val['bucket_starts_']['el_']
        for pos in range(len(self)):
            curr_len = buckets[pos + 1] - buckets[pos]
            bucket_content = (data + buckets[pos]).string(length=curr_len)
            yield f"[{pos}]", bucket_content

    def _bucket_children(self):
        data = self._val['data_']['el_']
        buckets = self._val['bucket_starts_']['el_']
        for pos in range(len(self)):
            curr_len = buckets[pos + 1] - buckets[pos] - 1
            bucket_type = self._value_type.array(curr_len)
            bucket_proxy = data[buckets[pos]].cast(bucket_type)
            yield f"[{pos}]", bucket_proxy

    def display_hint(self):
        return 'array'


def is_cista_vecvec(gdb_type):
    return str(gdb_type.strip_typedefs().unqualified()).startswith("cista::basic_vecvec")


def cista_vecvec_printer(val):
    if is_cista_vecvec(val.type):
        return CistaVecvecPrinter(val)
    return None

gdb.pretty_printers.append(cista_vecvec_printer)
