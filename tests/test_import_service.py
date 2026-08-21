from io import BytesIO

from services.import_service import ImportService


class DummyFile:
    def __init__(self, filename, payload):
        self.filename = filename
        self._payload = payload

    def read(self):
        return self._payload


class DummyRepo:
    def save(self, dataframe, metadata):
        return {"persisted": False, "backend": "test", "message": "ok"}


def test_csv_import_semicolon():
    payload = "Invoice_Number;TERMINAL;AMOUNT\n123;ITAPOA;100.50\n124;ITAPOA;200\n".encode("utf-8")
    service = ImportService(DummyRepo(), {"csv", "xlsx"}, ["Invoice_Number", "TERMINAL"])
    result = service.process(DummyFile("teste.csv", payload), {"email": "user@test"})
    assert result.rows == 2
    assert result.columns == 3
    assert result.missing_required_columns == []
