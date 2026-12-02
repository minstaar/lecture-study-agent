import asyncio


def test_server_exposes_the_study_tools():
    from lsa.mcp_server import server

    tools = asyncio.run(server.list_tools())
    names = {t.name for t in tools}
    assert {"open_lecture", "list_sections", "get_section", "listen_again", "search_slides",
            "save_explanation", "revise_sentence", "export_notes"} <= names
    save = next(t for t in tools if t.name == "save_explanation")
    assert "sentences" in str(save.inputSchema if hasattr(save, "inputSchema") else save.input_schema)
