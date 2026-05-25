import { ApiClientError } from '@/services/apiClient'

const ERROR_MESSAGES: Record<string, string> = {
  invalid_credentials: 'El correo o la contraseña no son correctos. Revisa tus credenciales.',
  email_already_registered: 'Ese correo ya está registrado. Inicia sesión en su lugar.',
  validation_error: 'Algunos campos necesitan atención. Revisa el formulario.',
  user_disabled: 'Esta cuenta está deshabilitada. Contacta a soporte para recuperar el acceso.',
  admin_required: 'Esta zona solo está disponible para usuarios administradores.',
  session_expired: 'Tu sesión expiró. Inicia sesión de nuevo para continuar.',
  image_too_large: 'La imagen seleccionada es demasiado grande.',
  unsupported_image_type: 'Usa una imagen JPG, PNG o WEBP.',
  cloudinary_not_configured: 'Las cargas de imágenes aún no están configuradas en el backend.',
  groq_not_configured: 'El análisis con IA aún no está configurado en el backend.',
  database_error: 'Algo salió mal al guardar los datos. Inténtalo de nuevo.',
}

export function getApiErrorMessage(error: unknown) {
  if (error instanceof ApiClientError) {
    return ERROR_MESSAGES[error.code] ?? error.message
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'Algo salió mal. Inténtalo de nuevo.'
}
