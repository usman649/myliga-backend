import os
from pyfcm import FCMNotification
from authentication.models import FcmToken

def push_notification(message_title: str, message_body: dict, fcm: str) -> bool:
    """
    Sends a push notification to a user.

    :param message_title: The title of the notification message.
    :param message_body: The body/content of the notification message.
    :param fcm: The FCM (Firebase Cloud Messaging) token of the user to receive the notification.
    :return: True if the push notification was successful, otherwise False.
    """
    push_service = FCMNotification(
        service_account_file=os.getcwd() + '/utils/champ-planner-firebase-adminsdk-fbsvc-7f3ee53573.json',
        project_id="champ-planner"
    )
    try:
        result = push_service.notify(
            fcm_token=fcm,
            notification_title=message_title,
            # notification_body=message_body,
            data_payload=message_body
        )
        print(result)
        return True
    except Exception as a:
        print(f"Failed while sending notification: {a}")
        return False


def send_notification_to_user(user_id, message_body: dict):
    fcm_tokens = FcmToken.objects.filter(user_id=user_id)
    count = 0
    for token in fcm_tokens:
        result = push_notification(message_title="Champ-planner", message_body=message_body, fcm=token.fcm_token)
        if not result:
            token.delete()
            continue
        count += 1
    if count > 0:
        return True
    return False