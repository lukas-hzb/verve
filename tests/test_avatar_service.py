import io
import unittest
from unittest.mock import patch

from PIL import Image
from werkzeug.datastructures import FileStorage

from app.services.avatar_service import AvatarService
from app.utils.exceptions import InvalidInputError


def upload(image_format):
    stream = io.BytesIO()
    Image.new('RGB', (32, 32)).save(stream, format=image_format)
    stream.seek(0)
    return FileStorage(stream, filename='avatar.jpg', content_type='image/jpeg')


class AvatarServiceTests(unittest.TestCase):
    def test_supported_formats_are_normalized(self):
        for image_format in ('JPEG', 'PNG', 'GIF'):
            with self.subTest(image_format=image_format):
                result = AvatarService.process(upload(image_format))
                self.assertTrue(result.startswith('data:image/jpeg;base64,'))

    def test_disguised_tiff_is_rejected_before_decoding(self):
        avatar = upload('TIFF')
        with patch('PIL.TiffImagePlugin.TiffImageFile._open') as decode:
            with self.assertRaises(InvalidInputError):
                AvatarService.process(avatar)
            decode.assert_not_called()

    def test_excessive_dimensions_are_reported_as_invalid_input(self):
        avatar = upload('PNG')
        with patch.object(Image, 'MAX_IMAGE_PIXELS', 100):
            with self.assertRaises(InvalidInputError):
                AvatarService.process(avatar)
