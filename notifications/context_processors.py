def unread_notifications(request):
    """
    Context processor to provide the count of unread notifications to all templates.
    """
    if request.user.is_authenticated:
        # Check if user has notifications relation
        try:
            count = request.user.notifications.filter(is_read=False).count()
        except Exception:
            count = 0
        return {'unread_notifications_count': count}
    return {'unread_notifications_count': 0}
