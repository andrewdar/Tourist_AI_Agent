from backend import bigquery_tools
from backend import google_calendar_tools

def test_list_tables(mock_bigquery_client):
    # Setup mock response
    mock_table = type('Table', (), {'table_id': 'test_table'})
    mock_bigquery_client.list_tables.return_value = [mock_table]

    # Call function
    result = bigquery_tools.list_tables()

    # Assertions
    assert result == ["test_table"]
    mock_bigquery_client.list_tables.assert_called_once_with(bigquery_tools.DATASET_ID)

def test_describe_table(mock_bigquery_client):
    mock_table = type('Table', (), {
        'schema': [
            type('SchemaField', (), {'name': 'id', 'field_type': 'INT64'}),
            type('SchemaField', (), {'name': 'name', 'field_type': 'STRING'})
        ]
    })
    mock_bigquery_client.get_table.return_value = mock_table

    result = bigquery_tools.describe_table("city")
    
    assert "id (INT64)" in result
    assert "name (STRING)" in result

def test_execute_sql_query(mock_bigquery_client):
    mock_query_job = mock_bigquery_client.query.return_value
    mock_query_job.result.return_value = [
        {"city_name": "Paris", "population": 2000000}
    ]

    result = bigquery_tools.execute_sql_query("SELECT city_name, population FROM city")

    assert result == [{"city_name": "Paris", "population": 2000000}]
    mock_bigquery_client.query.assert_called_once()

def test_add_to_calendar(mock_calendar_service):
    events = [
        {"summary": "Test Event", "start_time": "2023-10-25T10:00:00Z", "end_time": "2023-10-25T11:00:00Z"}
    ]
    
    # Setup mock chain: service.events().insert().execute()
    mock_events = mock_calendar_service.events.return_value
    mock_insert = mock_events.insert.return_value
    mock_insert.execute.return_value = {"summary": "Test Event", "htmlLink": "http://example.com/event"}
    
    result = google_calendar_tools.add_to_calendar(events)
    
    assert result["status"] == "success"
    assert len(result["events"]) == 1
    assert result["events"][0]["link"] == "http://example.com/event"
