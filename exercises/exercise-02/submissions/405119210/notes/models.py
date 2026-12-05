from django.db import models


class Note(models.Model):
    title = models.CharField(max_length=150)
    body = models.TextField(blank=True, default='')
    is_done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def to_dict(self):
        return {
            'id': self.pk,
            'title': self.title,
            'body': self.body,
            'is_done': self.is_done,
            'created_at': self.created_at.isoformat(),
        }

    def __str__(self):
        return self.title
