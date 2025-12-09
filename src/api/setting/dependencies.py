from fastapi import Depends, HTTPException, Request

from setting.service import SettingsService, get_settings_service


async def check_required_setting(
    request: Request, settings_service: SettingsService = Depends(get_settings_service)
):
    endpoint = request.scope.get("endpoint")
    required = getattr(endpoint, "_required_setting", None)

    if not required:
        return

    key, expected_value = required
    setting = await settings_service.get(key)

    if not setting or setting.value != expected_value:
        error_message = getattr(endpoint, "_required_setting_error_message", "Forbidden")
        raise HTTPException(status_code=403, detail=error_message)
