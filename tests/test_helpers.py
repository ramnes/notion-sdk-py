from types import AsyncGeneratorType, GeneratorType

import pytest

from notion_client.helpers import (
    async_collect_data_source_templates,
    async_collect_paginated_api,
    async_iterate_data_source_templates,
    async_iterate_paginated_api,
    collect_data_source_templates,
    collect_paginated_api,
    extract_block_id,
    extract_database_id,
    extract_notion_id,
    extract_page_id,
    get_id,
    get_url,
    is_equation_rich_text_item_response,
    is_full_block,
    is_full_comment,
    is_full_database,
    is_full_data_source,
    is_full_page,
    is_full_page_or_data_source,
    is_full_user,
    is_mention_rich_text_item_response,
    is_text_rich_text_item_response,
    iterate_data_source_templates,
    iterate_paginated_api,
    pick,
)


def test_pick():
    my_dict = {
        "Product": "Notion",
        "API": 2021,
        "python-sdk": "ramnes",
        "optional-variable": None,
    }
    assert pick(my_dict, "Product") == {"Product": "Notion"}
    assert pick(my_dict, "API", "python-sdk") == {
        "API": 2021,
        "python-sdk": "ramnes",
    }
    assert pick(my_dict, "optional-variable") == {"optional-variable": None}
    assert pick(my_dict, "start_cursor") == {}


def test_get_id():
    page_url = "https://notion.so/aahnik/Aahnik-Daw-621cc4c1ad324159bcea215ce18e03a8"
    page_id = "621cc4c1-ad32-4159-bcea-215ce18e03a8"
    db_url = "https://notion.so/aahnik/99572135464649bd95a14ff08f79c7a5?\
            v=f41969f937614159857f6a5725990649"
    db_id = "99572135-4646-49bd-95a1-4ff08f79c7a5"
    assert get_id(page_url) == page_id
    assert get_id(f"{page_url}/") == page_id
    assert get_id(db_url) == db_id
    with pytest.raises(ValueError):
        get_id("https://example.com")
    with pytest.raises(ValueError):
        get_id("https://notion.so/123")
    with pytest.raises(ValueError):
        get_id("https://notion.so/99572135464649b-d95a14ff08f79c7a5")


def test_get_url():
    dashed_id = "540f8e2b-7991-4654-ba10-3c5d8a03e10e"
    obj_id = "540f8e2b79914654ba103c5d8a03e10e"
    url = "https://notion.so/540f8e2b79914654ba103c5d8a03e10e"
    assert get_url(dashed_id) == url
    assert get_url(obj_id) == url
    with pytest.raises(ValueError):
        get_url("540f8e2b799-14654ba103c5d8a03-e10e")
        get_url("123abc")


@pytest.mark.vcr()
def test_iterate_paginated_api(client, page_id):
    children = [
        {"paragraph": {"rich_text": [{"text": {"content": f"paragraph {i}"}}]}}
        for i in range(5)
    ]
    client.blocks.children.append(block_id=page_id, children=children)

    generator = iterate_paginated_api(
        client.blocks.children.list, block_id=page_id, page_size=2
    )
    assert isinstance(generator, GeneratorType)
    results = [result for result in generator]
    assert len(results) == 5

    for result in results:
        client.blocks.delete(block_id=result["id"])

    generator = iterate_paginated_api(
        client.blocks.children.list, block_id=page_id, page_size=2
    )
    assert isinstance(generator, GeneratorType)
    results = [result for result in generator]
    assert len(results) == 0


@pytest.mark.vcr()
def test_collect_paginated_api(client):
    function = client.search
    results = collect_paginated_api(function)

    assert isinstance(results, list)
    assert results != []

    results_empty = collect_paginated_api(function, query="This should have no results")
    assert results_empty == []


@pytest.mark.vcr()
async def test_async_iterate_paginated_api(async_client, async_page_id):
    page_id = async_page_id
    children = [
        {"paragraph": {"rich_text": [{"text": {"content": f"paragraph {i}"}}]}}
        for i in range(5)
    ]
    await async_client.blocks.children.append(block_id=page_id, children=children)

    generator = async_iterate_paginated_api(
        async_client.blocks.children.list, block_id=page_id, page_size=2
    )
    assert isinstance(generator, AsyncGeneratorType)
    results = [result async for result in generator]
    assert len(results) == 5

    for result in results:
        await async_client.blocks.delete(block_id=result["id"])

    generator = async_iterate_paginated_api(
        async_client.blocks.children.list, block_id=page_id, page_size=2
    )
    assert isinstance(generator, AsyncGeneratorType)
    results = [result async for result in generator]
    assert len(results) == 0


@pytest.mark.vcr()
async def test_async_collect_paginated_api(async_client):
    function = async_client.search
    results = await async_collect_paginated_api(function)

    assert isinstance(results, list)
    assert results != []

    results_empty = await async_collect_paginated_api(
        function, query="This should have no results"
    )
    assert results_empty == []


@pytest.mark.vcr()
def test_is_full_block(client, block_id):
    response = client.blocks.retrieve(block_id=block_id)
    assert is_full_block(response)


@pytest.mark.vcr()
def test_is_full_page(client, page_id):
    response = client.pages.retrieve(page_id=page_id)
    assert is_full_page(response)


@pytest.mark.vcr()
def test_is_full_data_source(client, data_source_id):
    response = client.data_sources.retrieve(data_source_id=data_source_id)
    assert is_full_data_source(response)


@pytest.mark.vcr()
def test_is_full_database(client, database_id):
    response = client.databases.retrieve(database_id=database_id)
    assert is_full_database(response)


@pytest.mark.vcr()
def test_is_full_page_or_data_source(client, data_source_id, page_id):
    response = client.pages.retrieve(page_id=page_id)
    assert is_full_page_or_data_source(response)

    response = client.data_sources.retrieve(data_source_id=data_source_id)
    assert is_full_page_or_data_source(response)


def test_is_full_data_source_with_partial_response():
    partial = {"object": "data_source", "id": "data-source-id", "properties": {}}
    assert not is_full_data_source(partial)


def test_is_full_database_with_partial_response():
    partial = {"object": "database", "id": "database-id"}
    assert not is_full_database(partial)


def test_is_full_page_with_partial_response():
    partial = {"object": "page", "id": "page-id"}
    assert not is_full_page(partial)


def test_is_full_block_with_partial_response():
    partial = {"object": "block", "id": "block-id"}
    assert not is_full_block(partial)


def test_is_full_page_or_data_source_with_partial_response():
    partial_page = {"object": "page", "id": "page-id"}
    partial_data_source = {
        "object": "data_source",
        "id": "data-source-id",
        "properties": {},
    }
    assert not is_full_page_or_data_source(partial_page)
    assert not is_full_page_or_data_source(partial_data_source)


@pytest.mark.vcr()
def test_is_full_user(client):
    response = client.users.me()
    assert is_full_user(response)


def test_is_full_user_with_partial_response():
    assert not is_full_user({"object": "user", "id": "user-id"})
    assert not is_full_user({"object": "block", "id": "block-id", "type": "paragraph"})
    assert is_full_user({"object": "user", "id": "user-id", "type": "person"})


def test_is_full_comment_with_partial_response():
    assert not is_full_comment({"object": "comment", "id": "comment-id"})
    # A list response carries "type": "comment", but is not a comment.
    assert not is_full_comment({"object": "list", "type": "comment", "results": []})
    full = {
        "object": "comment",
        "id": "comment-id",
        "created_by": {"object": "user", "id": "user-id"},
        "rich_text": [],
    }
    assert is_full_comment(full)


@pytest.mark.vcr()
def test_is_full_comment(client, page_id, comment_id):
    response = client.comments.list(block_id=page_id)
    assert is_full_comment(response["results"][0])


@pytest.mark.vcr()
def test_is_text_rich_text_item_response(client, text_block_id):
    response = client.blocks.retrieve(block_id=text_block_id)
    assert is_text_rich_text_item_response(response["paragraph"]["rich_text"][0])


@pytest.mark.vcr()
def test_is_equation_rich_text_item_response(client, equation_block_id):
    response = client.blocks.retrieve(block_id=equation_block_id)
    assert is_equation_rich_text_item_response(response["paragraph"]["rich_text"][0])


@pytest.mark.vcr()
def test_is_mention_rich_text_item_response(client, mention_block_id):
    response = client.blocks.retrieve(block_id=mention_block_id)
    assert is_mention_rich_text_item_response(response["paragraph"]["rich_text"][0])


def test_extract_notion_id_with_standard_urls():
    examples = [
        {
            "url": "https://www.notion.so/myworkspace/My-Database-abc123def456789012345678901234ab",
            "expected": "abc123de-f456-7890-1234-5678901234ab",
        },
        {
            "url": "https://notion.site/Database-Name-123456781234123412341234567890ab",
            "expected": "12345678-1234-1234-1234-1234567890ab",
        },
    ]

    for example in examples:
        assert extract_notion_id(example["url"]) == example["expected"]


def test_extract_notion_id_prioritizes_path_over_query():
    """Test that path ID is prioritized over query parameters."""
    # This is the key fix - database ID in path should be extracted, not view ID in query
    url = "https://notion.so/workspace/MyDB-abc123def456789012345678901234ab?v=def456789012345678901234abcdef12"
    result = extract_notion_id(url)
    assert result == "abc123de-f456-7890-1234-5678901234ab"  # DB ID, not view ID


def test_extract_notion_id_prioritizes_path_over_page_in_query():
    """Test a database URL copied while one of its pages is open in side peek."""
    query = (
        "?v=def456789012345678901234abcdef12&p=123456781234123412341234567890ab&pm=s"
    )
    expected = "abc123de-f456-7890-1234-5678901234ab"
    for path in (
        "workspace/MyDB-abc123def456789012345678901234ab",
        "workspace/abc123def456789012345678901234ab",
        "ABC123DEF456789012345678901234AB",
    ):
        assert extract_database_id(f"https://www.notion.so/{path}{query}") == expected


def test_extract_notion_id_uses_query_when_no_path_id():
    """Test using query parameters when no path ID is available."""
    url = "https://notion.so/share?p=abc123def456789012345678901234ab"
    result = extract_notion_id(url)
    assert result == "abc123de-f456-7890-1234-5678901234ab"


def test_extract_notion_id_handles_formatted_uuids():
    uuid = "12345678-1234-1234-1234-123456789abc"
    assert extract_notion_id(uuid) == "12345678-1234-1234-1234-123456789abc"


def test_extract_notion_id_formats_compact_uuids():
    compact_uuid = "123456781234123412341234567890ab"
    assert extract_notion_id(compact_uuid) == "12345678-1234-1234-1234-1234567890ab"


def test_extract_notion_id_returns_none_for_invalid_inputs():
    invalid_inputs = ["", "not-a-url", "12345", None]
    for invalid_input in invalid_inputs:
        assert extract_notion_id(invalid_input) is None


def test_extract_notion_id_handles_different_domains():
    test_id = "abc123def456789012345678901234ab"
    expected = "abc123de-f456-7890-1234-5678901234ab"

    domains = [
        "https://notion.so/Page-" + test_id,
        "https://www.notion.so/Page-" + test_id,
        "https://notion.site/Page-" + test_id,
    ]

    for url in domains:
        assert extract_notion_id(url) == expected


def test_extract_notion_id_rejects_invalid_domains():
    invalid_urls = [
        "https://google.com/123456781234123412341234567890ab",
        "https://example.com/Page-abc123def456789012345678901234ab",
    ]

    for url in invalid_urls:
        assert extract_notion_id(url) is None


def test_extract_database_id():
    url = "https://www.notion.so/Tasks-abc123def456789012345678901234ab"
    assert extract_database_id(url) == "abc123de-f456-7890-1234-5678901234ab"


def test_extract_page_id():
    url = "https://www.notion.so/My-Page-123456781234123412341234567890ab"
    assert extract_page_id(url) == "12345678-1234-1234-1234-1234567890ab"


def test_extract_block_id_from_fragment():
    url = "https://www.notion.so/Page#block-def456789012345678901234abcdef12"
    assert extract_block_id(url) == "def45678-9012-3456-7890-1234abcdef12"


def test_extract_block_id_without_block_prefix():
    url = "https://www.notion.so/Page#def456789012345678901234abcdef12"
    assert extract_block_id(url) == "def45678-9012-3456-7890-1234abcdef12"


def test_extract_block_id_returns_none_without_fragment():
    assert extract_block_id("https://www.notion.so/Page") is None


def test_extract_block_id_fallback_to_general():
    uuid = "12345678-1234-1234-1234-123456789abc"
    assert extract_block_id(uuid) == "12345678-1234-1234-1234-123456789abc"


def test_extract_notion_id_case_insensitive():
    test_cases = [
        "ABC123DEF456789012345678901234AB",
        "abc123def456789012345678901234ab",
        "AbC123dEf456789012345678901234Ab",
    ]
    expected = "abc123de-f456-7890-1234-5678901234ab"

    for test_id in test_cases:
        assert extract_notion_id(test_id) == expected


def test_extract_notion_id_with_mixed_case_uuid():
    mixed_case_uuid = "12345678-1234-1234-1234-123456789ABC"
    expected = "12345678-1234-1234-1234-123456789abc"
    assert extract_notion_id(mixed_case_uuid) == expected


def test_extract_notion_id_with_whitespace():
    uuid_with_whitespace = "  12345678-1234-1234-1234-123456789abc  "
    expected = "12345678-1234-1234-1234-123456789abc"
    assert extract_notion_id(uuid_with_whitespace) == expected


def test_extract_notion_id_with_query_id_param():
    url = "https://notion.so/share?id=abc123def456789012345678901234ab"
    expected = "abc123de-f456-7890-1234-5678901234ab"
    assert extract_notion_id(url) == expected


def test_extract_notion_id_with_malformed_url():
    """Test handling malformed URLs that cause parsing exceptions."""
    # These should not crash and return None
    malformed_urls = [
        "https://notion.so/[invalid-url-chars]",
        "not-a-url-at-all",
        "",
        None,
    ]
    for url in malformed_urls:
        result = extract_notion_id(url)
        assert result is None, f"Expected None for {url}, got {result}"


def test_extract_notion_id_with_formatted_uuid_in_query():
    url = "https://notion.so/share?p=12345678-1234-1234-1234-123456789abc"
    expected = "12345678-1234-1234-1234-123456789abc"
    assert extract_notion_id(url) == expected


def test_extract_notion_id_with_fragment_fallback():
    url = "https://www.notion.so/Page#abc123def456789012345678901234ab"
    expected = "abc123de-f456-7890-1234-5678901234ab"
    assert extract_notion_id(url) == expected


def test_format_uuid_error_handling():
    """Test _format_uuid function error cases."""
    from notion_client.helpers import _format_uuid

    # Test invalid length
    try:
        _format_uuid("tooshort")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "32 characters" in str(e)

    # Test valid case
    result = _format_uuid("123456781234123412341234567890ab")
    assert result == "12345678-1234-1234-1234-1234567890ab"


def test_extract_block_id_exception_handling():
    """Test extract_block_id exception handling."""
    # Test with malformed URL that causes exception in parsing
    malformed_url = "https://notion.so/Page#[invalid-fragment]"
    result = extract_block_id(malformed_url)
    # Should fall back to general extraction and return None
    assert result is None


def test_extract_block_id_with_formatted_uuid_fragment():
    url = "https://www.notion.so/Page#12345678-1234-1234-1234-123456789abc"
    expected = "12345678-1234-1234-1234-123456789abc"
    assert extract_block_id(url) == expected


def test_extract_notion_id_empty_path():
    url = "https://notion.so/?p=abc123def456789012345678901234ab"
    expected = "abc123de-f456-7890-1234-5678901234ab"
    assert extract_notion_id(url) == expected


def test_extract_notion_id_empty_query_params():
    url = "https://notion.so/Page?p=&id="
    assert extract_notion_id(url) is None


def test_extract_notion_id_invalid_uuid_length_in_query():
    url = "https://notion.so/Page?p=tooshort"
    assert extract_notion_id(url) is None


def test_extract_notion_id_non_string_input():
    inputs = [123, [], {}, set()]
    for invalid_input in inputs:
        assert extract_notion_id(invalid_input) is None


def test_extract_notion_id_fragment_without_compact_match():
    url = "https://www.notion.so/Page#not-a-valid-uuid-fragment"
    assert extract_notion_id(url) is None


def test_extract_block_id_non_url_fallback():
    # This should fall back to extract_notion_id
    compact_uuid = "123456781234123412341234567890ab"
    expected = "12345678-1234-1234-1234-1234567890ab"
    assert extract_block_id(compact_uuid) == expected


def test_extract_block_id_url_without_protocol():
    result = extract_block_id("not-a-url-string")
    assert extract_notion_id("not-a-url-string") == result


def test_extract_notion_id_with_block_prefix_in_fragment():
    """Test fragment with 'block-' prefix in extract_notion_id (line 209)."""
    url = "https://www.notion.so/Page#block-abc123def456789012345678901234ab"
    expected = "abc123de-f456-7890-1234-5678901234ab"
    assert extract_notion_id(url) == expected


def test_extract_block_id_with_non_string_input():
    assert extract_block_id(None) is None
    assert extract_block_id(123) is None
    assert extract_block_id([]) is None


def test_extract_notion_id_url_parsing_exception():
    """Test exception handling in extract_notion_id URL parsing (lines 215-216)."""
    # Create a scenario that causes urlparse to fail
    # Using a very long string that might cause issues
    malformed_url = "https://" + "x" * 10000 + ".notion.so/test"
    result = extract_notion_id(malformed_url)
    # Should handle exception gracefully and return None
    assert result is None


def test_extract_block_id_url_parsing_exception():
    """Test exception handling in extract_block_id URL parsing."""
    # Use monkey patching to force the exception path specifically in extract_block_id
    import notion_client.helpers as helpers_module

    # Store original function
    original_urlparse = helpers_module.urlparse

    def mock_urlparse_exception(url):
        # Force an exception when parsing URLs in extract_block_id
        if "force-block-exception" in url:
            raise Exception(
                "Forced exception to test extract_block_id exception handling"
            )
        return original_urlparse(url)

    try:
        # Patch urlparse to throw exception during block ID URL parsing
        helpers_module.urlparse = mock_urlparse_exception

        # This should trigger the exception path in extract_block_id (lines 284-285)
        # The URL contains "://" so it enters the URL parsing path, then fails
        result = extract_block_id("https://notion.so/force-block-exception-test")
        assert (
            result is None
        ), "Should return None when exception occurs in extract_block_id"

    finally:
        # Restore original function
        helpers_module.urlparse = original_urlparse


@pytest.mark.vcr()
def test_iterate_data_source_templates(client, data_source_id):
    generator = iterate_data_source_templates(
        client.data_sources.list_templates,
        data_source_id=data_source_id,
    )
    assert isinstance(generator, GeneratorType)
    templates = [template for template in generator]
    assert isinstance(templates, list)


@pytest.mark.vcr()
def test_collect_data_source_templates(client, data_source_id):
    templates = collect_data_source_templates(
        client.data_sources.list_templates,
        data_source_id=data_source_id,
    )

    assert isinstance(templates, list)


@pytest.mark.vcr()
async def test_async_iterate_data_source_templates(
    async_client, async_test_data_source
):
    data_source_id = async_test_data_source

    generator = async_iterate_data_source_templates(
        async_client.data_sources.list_templates,
        data_source_id=data_source_id,
    )
    assert isinstance(generator, AsyncGeneratorType)
    templates = [template async for template in generator]
    assert isinstance(templates, list)


@pytest.mark.vcr()
async def test_async_collect_data_source_templates(
    async_client, async_test_data_source
):
    data_source_id = async_test_data_source

    templates = await async_collect_data_source_templates(
        async_client.data_sources.list_templates,
        data_source_id=data_source_id,
    )

    assert isinstance(templates, list)


def _paginator_pages(pages):
    """A fake endpoint returning the given pages in order."""
    calls = {"n": 0}

    def sync(**kwargs):
        page = pages[min(calls["n"], len(pages) - 1)]
        calls["n"] += 1
        return page

    async def asyncf(**kwargs):
        return sync(**kwargs)

    return sync, asyncf


async def test_async_paginator_stops_when_has_more_is_absent():
    """A response without has_more stopped sync and raised KeyError on async."""
    sync, asyncf = _paginator_pages([{"results": [1], "next_cursor": None}])
    assert list(iterate_paginated_api(sync)) == [1]
    sync, asyncf = _paginator_pages([{"results": [1], "next_cursor": None}])
    assert [x async for x in async_iterate_paginated_api(asyncf)] == [1]


async def test_async_paginator_stops_on_empty_cursor():
    """An empty-string cursor stopped sync and looped forever on async."""
    page = {"results": [1], "has_more": True, "next_cursor": ""}
    sync, asyncf = _paginator_pages([page])
    assert list(iterate_paginated_api(sync)) == [1]
    sync, asyncf = _paginator_pages([page])
    out = []
    async for x in async_iterate_paginated_api(asyncf):
        out.append(x)
        if len(out) > 3:
            pytest.fail("async paginator did not terminate on an empty cursor")
    assert out == [1]


async def test_paginators_follow_the_cursor_regardless_of_has_more():
    """Termination is the cursor alone, as in the JS SDK's iteratePaginatedAPI."""
    pages = [
        {"results": [1], "has_more": False, "next_cursor": "c1"},
        {"results": [2], "has_more": False, "next_cursor": None},
    ]
    seen = {"n": 0}

    def sync(**kwargs):
        page = pages[min(seen["n"], len(pages) - 1)]
        seen["n"] += 1
        return page

    async def asyncf(**kwargs):
        return sync(**kwargs)

    assert list(iterate_paginated_api(sync)) == [1, 2]
    seen["n"] = 0
    assert [x async for x in async_iterate_paginated_api(asyncf)] == [1, 2]
