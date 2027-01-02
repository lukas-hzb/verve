"""Serialize vocabulary content without changing its learning state."""

import csv
from io import StringIO
from app.services.verve_format import VerveFormat


class ExportSettingsError(ValueError):
    """Identify invalid settings without exposing exception details to clients."""

    MESSAGES = {
        'format': 'Choose Verve, CSV, TSV or TXT as the Export Format.',
        'separators': 'Choose different, non-empty Separators of up to 16 Characters.',
        'tsv': 'TSV uses a Tab between the Front and Back.',
        'delimiter': 'CSV and TSV need a single Field Separator and a Line Break between Cards.',
        'collision': 'A TXT Separator occurs in the Card Text. Choose another Separator or export as CSV.',
    }

    def __init__(self, code):
        super().__init__(code)
        self.code = code


class ExportService:
    MIME_TYPES = {'csv': 'text/csv', 'tsv': 'text/tab-separated-values', 'txt': 'text/plain',
                  'verve': 'application/vnd.verve+json'}

    @staticmethod
    def serialize(cards, file_format='verve', field_separator=None, card_separator='\\n', *, set_name=None):
        if file_format == 'verve':
            return VerveFormat.dumps(cards, set_name)
        if file_format not in ExportService.MIME_TYPES:
            raise ExportSettingsError('format')

        def decode(value):
            return value.replace('\\n', '\n').replace('\\t', '\t').replace('\\r', '\r')

        field = decode(field_separator if field_separator is not None else (',' if file_format == 'csv' else '\t'))
        between = decode(card_separator)
        if (not field or not between or len(field) > 16 or len(between) > 16
                or '\0' in field + between or field in between or between in field):
            raise ExportSettingsError('separators')
        if file_format == 'tsv' and field != '\t':
            raise ExportSettingsError('tsv')
        if file_format != 'txt' and (len(field) != 1 or field in '\r\n"' or between != '\n'):
            raise ExportSettingsError('delimiter')

        rows = [(card['front'], card['back']) for card in cards]
        if between == '\n' and len(field) == 1 and field not in '\r\n"':
            output = StringIO(newline='')
            writer = csv.writer(output, delimiter=field, lineterminator='\r\n')
            writer.writerows(rows)
            return output.getvalue()

        # Custom TXT separators have no quoting convention in the importer.
        if any(field in value or between in value for row in rows for value in row):
            raise ExportSettingsError('collision')
        return between.join(field.join(row) for row in rows)
