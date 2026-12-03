from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Any, Callable, TypeVar, cast

from lxml import etree

from pygef.bore import BoreData
from pygef.cpt import CPTData

T = TypeVar("T", CPTData, BoreData)

_PARSER_OPTIONS: dict[str, Any] = dict(resolve_entities=False, dtd_validation=False)
BaseParser = etree.XMLParser(**_PARSER_OPTIONS)
# for already decoded str content: encoded as utf-8, overriding the declaration
Utf8Parser = etree.XMLParser(**_PARSER_OPTIONS, encoding="utf-8")


def parse_xml_root(file: io.BytesIO | Path | str) -> etree.Element:
    """
    Parse the XML root element from a file path, BytesIO or XML content string.

    A content string is encoded to utf-8 bytes first (lxml refuses str input
    that carries an XML encoding declaration) and parsed as utf-8, ignoring
    whatever encoding the declaration states.
    """
    if isinstance(file, str) and not os.path.exists(file):
        return etree.fromstring(file.encode("utf-8"), parser=Utf8Parser)
    return etree.parse(file, parser=BaseParser).getroot()


def read_xml(
    root: etree.Element,
    constructor: Callable[..., T],
    resolver_schema: dict[str, Any],
    payload_root: str,
) -> list[T]:
    namespaces = root.nsmap
    dd = root.find(payload_root, namespaces)

    # test xml has the correct payload root
    if dd is None:
        raise SyntaxError(
            "Could not read BRO XML file, incorrect payload root. Did you obtain the data from the BRO RESTful API?"
        )

    out: list[T] = []

    payloads = dd.findall("./*")
    for payload in payloads:
        # kwargs of attribute: value
        resolved = dict()

        for atrib, d in resolver_schema.items():
            d = cast(dict[str, Any], d)
            el = payload.find(d["xpath"], payload.nsmap)

            if el is not None:
                if "resolver" in d:
                    func = d["resolver"]

                    if "el-attr" in d:
                        el = getattr(el, d["el-attr"])

                    # ignore mypy error as it thinks we get a
                    # str from the dict
                    resolved[atrib] = func(el, namespaces=namespaces)
                else:
                    resolved[atrib] = el.text
            else:
                resolved[atrib] = None
        out.append(constructor(**resolved))

    return out
