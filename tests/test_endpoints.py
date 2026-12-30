import pytest
import io
import json

from notion_client.helpers import is_full_view


@pytest.mark.vcr()
def test_pages_create(client, parent_page_id):
    response = client.pages.create(
        parent={"page_id": parent_page_id},
        properties={
            "title": [{"text": {"content": "Test Page"}}],
        },
        children=[],
    )

    assert response["object"] == "page"

    # cleanup
    client.blocks.delete(block_id=response["id"])


@pytest.mark.vcr()
def test_pages_retrieve(client, page_id):
    response = client.pages.retrieve(page_id=page_id)
    assert response["object"] == "page"


@pytest.mark.vcr()
def test_pages_update(client, page_id):
    icon = {"type": "emoji", "emoji": "🛴"}

    response = client.pages.update(page_id=page_id, icon=icon)
    assert response["icon"]

    response = client.pages.update(page_id=page_id, icon=None)
    assert response["icon"] is None


@pytest.mark.vcr()
def test_pages_properties_retrieve(client, page_id):
    response = client.pages.properties.retrieve(page_id=page_id, property_id="title")
    assert response["results"][0]["type"] == "title"


@pytest.mark.vcr()
def test_blocks_children_create(client, page_id) -> str:
    children = [
        {"paragraph": {"rich_text": [{"text": {"content": "I'm a paragraph."}}]}}
    ]

    response = client.blocks.children.append(block_id=page_id, children=children)

    assert response["object"] == "list"
    assert len(response["results"]) > 0
    assert response["results"][0]["id"]


@pytest.mark.vcr()
def test_blocks_children_list(client, page_id):
    response = client.blocks.children.list(block_id=page_id)
    assert response["object"] == "list"
    assert response["type"] == "block"


# Meeting notes require a plan with AI meeting notes enabled, so we can't record
# a cassette with our test integration. Using mocks instead.
def test_blocks_meeting_notes_create_from_file_upload(client, mocker):
    mock_response = {"object": "block", "id": "bc2fc1d3-db8b-45c5-a222-27595b15aea7"}
    mock_request = mocker.patch.object(client, "request", return_value=mock_response)

    source = {
        "type": "file_upload",
        "file_upload_id": "a02fc1d3-db8b-45c5-a222-27595b15aea7",
    }
    parent = {"type": "page_id", "page_id": "c02fc1d3-db8b-45c5-a222-27595b15aea7"}

    response = client.blocks.meeting_notes.create(
        source=source,
        parent=parent,
        title="Weekly sync",
        language="en",
        options={"kickoff_summary": True},
    )

    assert response["object"] == "block"
    mock_request.assert_called_once_with(
        path="blocks/meeting_notes",
        method="POST",
        body={
            "title": "Weekly sync",
            "language": "en",
            "options": {"kickoff_summary": True},
            "source": source,
            "parent": parent,
        },
        auth=None,
    )


def test_blocks_meeting_notes_create_from_block(client, mocker):
    mock_response = {"object": "block", "id": "bc2fc1d3-db8b-45c5-a222-27595b15aea7"}
    mock_request = mocker.patch.object(client, "request", return_value=mock_response)

    source = {"type": "block", "block_id": "a02fc1d3-db8b-45c5-a222-27595b15aea7"}

    response = client.blocks.meeting_notes.create(source=source)

    assert response["object"] == "block"
    mock_request.assert_called_once_with(
        path="blocks/meeting_notes",
        method="POST",
        body={"source": source},
        auth=None,
    )


def test_blocks_meeting_notes_query(client, mocker):
    mock_response = {"object": "list", "results": [], "has_more": False}
    mock_request = mocker.patch.object(client, "request", return_value=mock_response)

    response = client.blocks.meeting_notes.query()

    assert response["object"] == "list"
    mock_request.assert_called_once_with(
        path="blocks/meeting_notes/query",
        method="POST",
        body={},
        auth=None,
    )


@pytest.mark.vcr()
def test_blocks_retrieve(client, block_id):
    response = client.blocks.retrieve(block_id=block_id)
    assert response["object"] == "block"
    assert response["type"] == "paragraph"


@pytest.mark.vcr()
def test_blocks_update(client, block_id):
    new_plain_text = "I'm an updated paragraph."
    new_text = {
        "rich_text": [
            {
                "text": {"content": new_plain_text},
                "annotations": {"bold": True, "color": "red_background"},
            }
        ]
    }
    response = client.blocks.update(block_id=block_id, paragraph=new_text)

    assert response["paragraph"]["rich_text"][0]["plain_text"]


@pytest.mark.vcr()
def test_blocks_delete(client, block_id):
    client.blocks.delete(block_id=block_id)

    new_retrieve = client.blocks.retrieve(block_id=block_id)
    assert new_retrieve["archived"]

    client.blocks.update(block_id=block_id, archived=False)


@pytest.mark.vcr()
def test_users_list(client):
    response = client.users.list()
    assert response["type"] == "user"


@pytest.mark.vcr()
def test_users_me(client):
    response = client.users.me()
    assert response["type"] == "bot"
    assert response["id"]


@pytest.mark.vcr()
def test_users_retrieve(client):
    me = client.users.me()
    response = client.users.retrieve(me["id"])

    me.pop("request_id", None)
    response.pop("request_id", None)

    assert response == me


@pytest.mark.vcr()
def test_search(client, page_id):
    payload = {
        "query": page_id,
        "sort": {
            "direction": "descending",
            "timestamp": "last_edited_time",
        },
    }

    response = client.search(**payload)
    assert response["object"] == "list"


@pytest.mark.vcr()
def test_databases_create(client, page_id):
    properties = {
        "Name": {"title": {}},  # required property
    }
    title = [{"type": "text", "text": {"content": "Test Database"}}]
    parent = {"type": "page_id", "page_id": page_id}
    response = client.databases.create(
        **{"parent": parent, "title": title, "properties": properties}
    )

    assert response["object"] == "database"


@pytest.mark.vcr()
def test_databases_retrieve(client, database_id):
    response = client.databases.retrieve(database_id)
    assert response["object"] == "database"


@pytest.mark.vcr()
def test_databases_update(client, database_id):
    icon = {"type": "emoji", "emoji": "🔥"}

    response = client.databases.update(database_id=database_id, icon=icon)
    assert response["icon"]


@pytest.mark.vcr()
def test_data_sources_create(client, database_id):
    title = [{"type": "text", "text": {"content": "Test DataSource"}}]
    properties = {"Name": {"title": {}}}
    parent = {"type": "database_id", "database_id": database_id}
    response = client.data_sources.create(
        parent=parent, title=title, properties=properties
    )
    assert response["object"] == "data_source"


@pytest.mark.vcr()
def test_data_sources_retrieve(client, data_source_id):
    response = client.data_sources.retrieve(data_source_id)
    assert response["object"] == "data_source"


@pytest.mark.vcr()
def test_data_sources_query(client, data_source_id):
    response = client.data_sources.query(data_source_id)
    assert response["object"] == "list"


@pytest.mark.vcr()
def test_data_sources_update(client, data_source_id):
    new_title = [{"type": "text", "text": {"content": "Updated DataSource"}}]
    response = client.data_sources.update(data_source_id, title=new_title)
    assert response["object"] == "data_source"
    assert response["title"][0]["text"]["content"] == "Updated DataSource"


@pytest.mark.vcr()
def test_data_sources_list_templates(client, data_source_id):
    response = client.data_sources.list_templates(data_source_id=data_source_id)
    assert isinstance(response["templates"], list)
    assert isinstance(response["has_more"], bool)
    assert "next_cursor" in response


@pytest.mark.vcr()
def test_views_list(client, database_id):
    response = client.views.list(database_id=database_id)
    assert response["object"] == "list"
    assert response["type"] == "view"


@pytest.mark.vcr()
def test_views_create(client, database_id, data_source_id):
    response = client.views.create(
        database_id=database_id,
        data_source_id=data_source_id,
        name="Test View",
        type="table",
    )
    assert response["object"] == "view"
    assert is_full_view(response)
    assert response["name"] == "Test View"

    # cleanup
    client.views.delete(view_id=response["id"])


@pytest.mark.vcr()
def test_views_retrieve(client, view_id):
    response = client.views.retrieve(view_id=view_id)
    assert response["object"] == "view"
    assert is_full_view(response)
    assert response["id"] == view_id


@pytest.mark.vcr()
def test_views_update(client, view_id):
    response = client.views.update(view_id=view_id, name="Updated View")
    assert response["object"] == "view"
    assert is_full_view(response)
    assert response["name"] == "Updated View"


@pytest.mark.vcr()
def test_views_delete(client, database_id, data_source_id):
    view = client.views.create(
        database_id=database_id,
        data_source_id=data_source_id,
        name="View to Delete",
        type="table",
    )
    response = client.views.delete(view_id=view["id"])
    assert response["object"] == "view"


@pytest.mark.vcr()
def test_views_queries_create(client, view_id):
    response = client.views.queries.create(view_id=view_id)
    assert response["object"] == "view_query"
    assert response["view_id"] == view_id


@pytest.mark.vcr()
def test_views_queries_results(client, view_id):
    query = client.views.queries.create(view_id=view_id)
    response = client.views.queries.results(view_id=view_id, query_id=query["id"])
    assert response["object"] == "list"
    assert response["type"] == "page"


@pytest.mark.vcr()
def test_views_queries_delete(client, view_id):
    query = client.views.queries.create(view_id=view_id)
    response = client.views.queries.delete(view_id=view_id, query_id=query["id"])
    assert response["object"] == "view_query"
    assert response["deleted"] is True


@pytest.mark.vcr()
def test_custom_emojis_list(client):
    response = client.custom_emojis.list()
    assert response["object"] == "list"
    assert response["type"] == "custom_emoji"
    assert isinstance(response["results"], list)


@pytest.mark.vcr()
def test_comments_create(client, page_id):
    parent = {"page_id": page_id}
    rich_text = [
        {
            "text": {
                "content": "This is a test comment.",
            },
        },
    ]

    response = client.comments.create(parent=parent, rich_text=rich_text)
    assert response


@pytest.mark.vcr()
def test_comments_list(client, page_id, comment_id):
    response = client.comments.list(block_id=page_id)
    assert response["object"] == "list"
    assert response["results"] != []


@pytest.mark.vcr()
def test_comments_retrieve(client, comment_id):
    response = client.comments.retrieve(comment_id=comment_id)
    assert response["object"] == "comment"
    assert response["id"] == comment_id


@pytest.mark.vcr()
def test_comments_update(client, comment_id):
    rich_text = [{"text": {"content": "Updated comment."}}]
    response = client.comments.update(comment_id=comment_id, rich_text=rich_text)
    assert response["object"] == "comment"
    assert response["id"] == comment_id
    assert response["rich_text"][0]["plain_text"] == "Updated comment."


@pytest.mark.vcr()
def test_comments_delete(client, comment_id):
    response = client.comments.delete(comment_id=comment_id)
    assert response["object"] == "comment"
    assert response["id"] == comment_id


@pytest.mark.vcr()
def test_pages_retrieve_markdown(client, page_id):
    response = client.pages.retrieve_markdown(page_id=page_id)
    assert response["object"] == "page_markdown"


@pytest.mark.vcr()
def test_pages_update_markdown(client, page_id):
    response = client.pages.update_markdown(
        page_id=page_id,
        type="insert_content",
        insert_content={"content": "## New Section\n\nHello from markdown."},
    )
    assert response["object"] == "page_markdown"


@pytest.mark.vcr()
def test_async_tasks_retrieve(client, page_id):
    update_response = client.pages.update_markdown(
        page_id=page_id,
        type="insert_content",
        insert_content={"content": "# Hello\n\nAsync test content."},
        allow_async=True,
    )
    assert update_response["object"] == "async_task"
    task_id = update_response["id"]

    response = client.async_tasks.retrieve(task_id=task_id)
    assert response["object"] == "async_task"
    assert response["id"] == task_id


@pytest.mark.vcr()
def test_pages_delete(client, page_id):
    response = client.blocks.delete(block_id=page_id)
    assert response

    client.pages.update(page_id=page_id, archived=False)


@pytest.mark.vcr()
def test_file_uploads_create(client):
    """Test creating a file upload"""
    response = client.file_uploads.create(
        mode="single_part", filename="test_file.txt", content_type="text/plain"
    )

    assert response["object"] == "file_upload"
    assert response["filename"] == "test_file.txt"
    assert response["content_type"] == "text/plain"
    assert "id" in response


# Multipart uploads require a paid plan, so we can't record a cassette
# with our test integration. Using a mock instead.
def test_file_uploads_create_multipart(client, mocker):
    """Test creating a multipart file upload"""
    mock_response = {
        "object": "file_upload",
        "id": "upload_abc",
        "filename": "large_file.pdf",
        "content_type": "application/pdf",
        "number_of_parts": {"total": 3, "sent": 0},
        "status": "pending",
    }
    mocker.patch.object(client, "request", return_value=mock_response)

    response = client.file_uploads.create(
        mode="multi_part",
        filename="large_file.pdf",
        content_type="application/pdf",
        number_of_parts=3,
    )

    assert response["object"] == "file_upload"
    assert response["filename"] == "large_file.pdf"
    assert response["content_type"] == "application/pdf"
    assert response["number_of_parts"]["total"] == 3
    assert "id" in response


@pytest.mark.vcr()
def test_file_uploads_create_external(client):
    """Test creating an external file upload"""
    response = client.file_uploads.create(
        mode="external_url",
        filename="test_file.pdf",
        external_url="https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
    )

    assert response["object"] == "file_upload"
    assert response["filename"] == "test_file.pdf"
    assert "id" in response


@pytest.mark.vcr()
def test_file_uploads_retrieve(client, single_file_upload_id):
    """Test retrieving a file upload"""
    response = client.file_uploads.retrieve(file_upload_id=single_file_upload_id)

    assert response["object"] == "file_upload"
    assert response["id"] == single_file_upload_id
    assert response["filename"] == "test_file_small.txt"
    assert response["content_type"] == "text/plain"


@pytest.mark.vcr()
def test_file_uploads_list(client):
    """Test listing file uploads"""
    response = client.file_uploads.list()

    assert response["object"] == "list"
    assert response["type"] == "file_upload"
    assert isinstance(response["results"], list)
    assert isinstance(response["has_more"], bool)


@pytest.mark.vcr()
def test_file_uploads_list_with_status_filter(client, setup_file_uploads_ids):
    """Test listing file uploads with status filter"""
    _ = setup_file_uploads_ids
    response = client.file_uploads.list(status="pending")

    assert response["object"] == "list"
    assert response["type"] == "file_upload"
    assert isinstance(response["results"], list)
    assert all(upload["status"] == "pending" for upload in response["results"])


@pytest.mark.vcr()
def test_file_uploads_list_with_start_cursor(client, setup_file_uploads_ids):
    """Test listing file uploads with start cursor"""
    _ = setup_file_uploads_ids
    response_1 = client.file_uploads.list()

    response = client.file_uploads.list(start_cursor=response_1["results"][0]["id"])

    assert response["object"] == "list"
    assert response["type"] == "file_upload"
    assert isinstance(response["results"], list)
    assert isinstance(response["has_more"], bool)


@pytest.mark.vcr()
def test_file_uploads_list_with_pagination(client, setup_file_uploads_ids):
    """Test listing file uploads with pagination"""
    _ = setup_file_uploads_ids
    response = client.file_uploads.list(page_size=5)

    assert response["object"] == "list"
    assert response["type"] == "file_upload"
    assert isinstance(response["results"], list)
    assert len(response["results"]) <= 5


@pytest.mark.vcr()
def test_file_uploads_send(client, pending_single_file_upload_id):
    """Test sending a file upload"""
    # Create test file content
    test_content = b"This is test file content"
    file_obj = io.BytesIO(test_content)
    file_obj.name = "test_file_small.txt"

    # Send the file
    response = client.file_uploads.send(
        file_upload_id=pending_single_file_upload_id, file=file_obj
    )

    assert response["object"] == "file_upload"
    assert response["id"] == pending_single_file_upload_id
    assert response["status"] == "uploaded"
    assert response["filename"] == "test_file_small.txt"
    assert response["content_type"] == "text/plain"


# Multipart uploads require a paid plan, so we can't record a cassette
# with our test integration. Using a mock instead.
def test_file_uploads_send_multipart(client, mocker):
    """Test sending a multipart file upload"""
    upload_id = "upload_abc"
    mock_response = {
        "object": "file_upload",
        "id": upload_id,
        "status": "pending",
        "filename": "test_file_multi.txt",
        "content_type": "text/plain",
        "number_of_parts": {"total": 3, "sent": 1},
    }
    mocker.patch.object(client, "request", return_value=mock_response)

    test_content_part1 = b"A" * (10 * 1024 * 1024)
    file_part1 = io.BytesIO(test_content_part1)
    file_part1.name = "test_file_multi.txt.sf-part1"

    response = client.file_uploads.send(
        file_upload_id=upload_id, file=file_part1, part_number="1"
    )

    assert response["object"] == "file_upload"
    assert response["id"] == upload_id
    assert response["status"] == "pending"
    assert response["filename"] == "test_file_multi.txt"
    assert response["content_type"] == "text/plain"
    assert response["number_of_parts"]["total"] == 3
    assert response["number_of_parts"]["sent"] == 1


# Multipart uploads require a paid plan, so we can't record a cassette
# with our test integration. Using a mock instead.
def test_file_uploads_complete(client, mocker):
    """Test completing a file upload"""
    upload_id = "upload_abc"
    mock_response = {
        "object": "file_upload",
        "id": upload_id,
        "status": "uploaded",
        "filename": "test_file_multi.txt",
        "content_type": "text/plain",
        "number_of_parts": {"total": 3, "sent": 3},
    }
    mocker.patch.object(client, "request", return_value=mock_response)

    response = client.file_uploads.complete(file_upload_id=upload_id)

    assert response["object"] == "file_upload"
    assert response["id"] == upload_id
    assert response["status"] == "uploaded"
    assert response["filename"] == "test_file_multi.txt"
    assert response["content_type"] == "text/plain"
    assert response["number_of_parts"]["total"] == 3
    assert response["number_of_parts"]["sent"] == 3


def test_oauth_introspect(client, mocker):
    """Test OAuth token introspection with mock - tests Basic auth encoding"""
    mock_response = {"active": False, "request_id": "test-request-id"}

    mock_send = mocker.patch.object(
        client.client,
        "send",
        return_value=mocker.Mock(
            json=lambda: mock_response, raise_for_status=lambda: None
        ),
    )

    response = client.oauth.introspect(
        client_id="test_client_id",
        client_secret="test_client_secret",
        token="test_token",
    )

    assert "active" in response
    assert isinstance(response["active"], bool)

    mock_send.assert_called_once()
    request = mock_send.call_args[0][0]
    assert "Authorization" in request.headers
    assert request.headers["Authorization"].startswith("Basic ")
    assert (
        request.headers["Authorization"]
        == "Basic dGVzdF9jbGllbnRfaWQ6dGVzdF9jbGllbnRfc2VjcmV0"
    )


def test_oauth_token_with_basic_auth(client, mocker):
    """Test OAuth token exchange with Basic auth - exercises auth encoding path"""
    mock_response = {
        "access_token": "secret_test_token",
        "token_type": "bearer",
        "bot_id": "bot_123",
    }

    mock_send = mocker.patch.object(
        client.client,
        "send",
        return_value=mocker.Mock(
            json=lambda: mock_response, raise_for_status=lambda: None
        ),
    )

    response = client.oauth.token(
        client_id="test_client_id",
        client_secret="test_client_secret",
        grant_type="authorization_code",
        code="test_code",
        redirect_uri="http://localhost:3000/callback",
    )

    assert response["access_token"] == "secret_test_token"

    mock_send.assert_called_once()
    request = mock_send.call_args[0][0]
    assert "Authorization" in request.headers
    assert request.headers["Authorization"].startswith("Basic ")
    import base64

    expected = base64.b64encode(b"test_client_id:test_client_secret").decode()
    assert request.headers["Authorization"] == f"Basic {expected}"


def test_oauth_revoke_with_basic_auth(client, mocker):
    """Test OAuth revoke with Basic auth - exercises auth encoding path"""
    mock_response = {}

    mock_send = mocker.patch.object(
        client.client,
        "send",
        return_value=mocker.Mock(
            json=lambda: mock_response, raise_for_status=lambda: None
        ),
    )

    response = client.oauth.revoke(
        client_id="test_client_id",
        client_secret="test_client_secret",
        token="test_token",
        betas=["example-2026-11-01"],
    )

    assert response == {}

    mock_send.assert_called_once()
    request = mock_send.call_args[0][0]
    assert "Authorization" in request.headers
    assert request.headers["Authorization"].startswith("Basic ")
    assert request.headers["Notion-Beta"] == "example-2026-11-01"


def test_oauth_revoke(client, mocker):
    """Test OAuth token revocation with mock (can't use cassette - token becomes invalid)"""
    mock_response = {}
    mock_request = mocker.patch.object(client, "request", return_value=mock_response)

    response = client.oauth.revoke(
        client_id="test_client_id",
        client_secret="test_client_secret",
        token="test_token",
    )

    assert response == {}
    mock_request.assert_called_once_with(
        path="oauth/revoke",
        method="POST",
        body={"token": "test_token"},
        auth={"client_id": "test_client_id", "client_secret": "test_client_secret"},
    )


def test_oauth_token_authorization_code(client, mocker):
    mock_response = {
        "access_token": "secret_test_token",
        "token_type": "bearer",
        "bot_id": "bot_123",
        "workspace_id": "ws_456",
        "workspace_name": "Test Workspace",
        "owner": {"type": "user", "user": {"object": "user", "id": "user_789"}},
    }

    mock_request = mocker.patch.object(client, "request", return_value=mock_response)

    response = client.oauth.token(
        client_id="test_client_id",
        client_secret="test_client_secret",
        grant_type="authorization_code",
        code="test_code",
        redirect_uri="http://localhost:3000/callback",
    )

    assert response["access_token"] == "secret_test_token"
    assert response["bot_id"] == "bot_123"
    mock_request.assert_called_once()
    call_kwargs = mock_request.call_args[1]
    assert call_kwargs["path"] == "oauth/token"
    assert call_kwargs["method"] == "POST"
    assert call_kwargs["auth"] == {
        "client_id": "test_client_id",
        "client_secret": "test_client_secret",
    }


def test_oauth_token_refresh_token(client, mocker):
    mock_response = {
        "access_token": "secret_refreshed_token",
        "token_type": "bearer",
        "bot_id": "bot_123",
    }

    mock_request = mocker.patch.object(client, "request", return_value=mock_response)

    response = client.oauth.token(
        client_id="test_client_id",
        client_secret="test_client_secret",
        grant_type="refresh_token",
        refresh_token="test_refresh_token",
    )

    assert response["access_token"] == "secret_refreshed_token"
    mock_request.assert_called_once()
    call_kwargs = mock_request.call_args[1]
    assert call_kwargs["path"] == "oauth/token"


def test_betas(client, mocker):
    mock_send = mocker.patch.object(
        client.client,
        "send",
        return_value=mocker.Mock(json=lambda: {}, raise_for_status=lambda: None),
    )

    status_filter = {"property": "Status", "status": {"group_equals": "In progress"}}

    client.data_sources.query(
        data_source_id="tasks",
        betas=["status-group-filters-2026-10-06"],
        filter=status_filter,
    )
    client.users.me(betas=["a", "b"])
    client.users.me(betas=[])
    client.users.me()

    requests = [call.args[0] for call in mock_send.call_args_list]
    assert json.loads(requests[0].content) == {"filter": status_filter}
    assert [request.headers.get("Notion-Beta") for request in requests] == [
        "status-group-filters-2026-10-06",
        "a, b",
        None,
        None,
    ]


async def test_async_betas(async_client, mocker):
    mock_send = mocker.patch.object(
        async_client.client,
        "send",
        return_value=mocker.Mock(json=lambda: {}, raise_for_status=lambda: None),
    )

    await async_client.users.me(betas=["a", "b"])

    assert mock_send.call_args.args[0].headers["Notion-Beta"] == "a, b"


@pytest.mark.vcr()
def test_move_pages(client, page_id):
    target_parent = client.pages.create(
        parent={"page_id": page_id},
        properties={"title": [{"text": {"content": "Target Parent"}}]},
    )

    page_to_move = client.pages.create(
        parent={"page_id": page_id},
        properties={"title": [{"text": {"content": "Moving Page"}}]},
    )

    response = client.pages.move(
        page_id=page_to_move["id"], parent={"page_id": target_parent["id"]}
    )

    assert response["object"] == "page"
    assert response["parent"]["page_id"] == target_parent["id"]
    assert response["id"] == page_to_move["id"]

    client.blocks.delete(block_id=page_to_move["id"])
    client.blocks.delete(block_id=target_parent["id"])
