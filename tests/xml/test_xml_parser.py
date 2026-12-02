from pygef.broxml.xml_parser import parse_xml_root


def test_xml_string_ignores_encoding_declaration() -> None:
    # a str is already decoded; its declared encoding must not be re-applied
    root = parse_xml_root(
        '<?xml version="1.0" encoding="ISO-8859-1"?><a>coëfficiënt</a>'
    )
    assert root.text == "coëfficiënt"
