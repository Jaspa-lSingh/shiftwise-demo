from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator
import magic
import os

def validate_file_size(value):
    filesize = value.size
    
    if filesize > 10 * 1024 * 1024:  # 10MB
        raise ValidationError(_("The maximum file size that can be uploaded is 10MB"))
    else:
        return value

def validate_file_type(value):
    valid_mime_types = ['image/jpeg', 'image/png', 'image/gif', 'application/pdf', 
                       'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
    
    file_mime_type = magic.from_buffer(value.read(1024), mime=True)
    if file_mime_type not in valid_mime_types:
        raise ValidationError(_('Unsupported file type.'))
    
    value.seek(0)
    return value

def validate_file_name(value):
    file_name = value.name
    if len(file_name) > 50:
        raise ValidationError(_('File name is too long.'))
    
    # Check for dangerous characters
    dangerous_chars = ['..', '/', '\\', ':', '*', '?', '"', '<', '>', '|']
    if any(char in file_name for char in dangerous_chars):
        raise ValidationError(_('File name contains invalid characters.'))
    
    return value

class SecureFileValidator:
    def __init__(self, max_size=10*1024*1024, allowed_extensions=None, allowed_mime_types=None):
        self.max_size = max_size
        self.allowed_extensions = allowed_extensions or ['jpg', 'jpeg', 'png', 'gif', 'pdf', 'doc', 'docx']
        self.allowed_mime_types = allowed_mime_types or ['image/jpeg', 'image/png', 'image/gif', 
                                                       'application/pdf', 'application/msword',
                                                       'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
        
    def __call__(self, value):
        # Size validation
        if value.size > self.max_size:
            raise ValidationError(_(f'File size must not exceed {self.max_size/1024/1024}MB'))
        
        # Extension validation
        ext = os.path.splitext(value.name)[1][1:].lower()
        if ext not in self.allowed_extensions:
            raise ValidationError(_('File type not supported.'))
        
        # MIME type validation
        file_mime_type = magic.from_buffer(value.read(1024), mime=True)
        if file_mime_type not in self.allowed_mime_types:
            raise ValidationError(_('File type not supported.'))
        
        # Reset file pointer
        value.seek(0)
        
        # Filename validation
        validate_file_name(value)
        
        return value 