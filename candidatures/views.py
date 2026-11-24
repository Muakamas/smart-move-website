from pathlib import Path

from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from .models import PrivateDocument


@staff_member_required
def download_document(request, pk):
    """Seul un membre de l'équipe autorisé peut ouvrir un document de candidat."""
    if not request.user.has_perm("candidatures.view_privatedocument"):
        raise PermissionDenied
    doc = get_object_or_404(PrivateDocument, pk=pk)
    model = doc.content_type.model_class()
    if model is None or not request.user.has_perm(f"candidatures.view_{model._meta.model_name}"):
        raise PermissionDenied
    try:
        handle = doc.file.open("rb")
    except FileNotFoundError:
        raise Http404
    response = FileResponse(handle, as_attachment=True, filename=f"{doc.kind}-{doc.pk}{Path(doc.file.name).suffix}", content_type=doc.mime)
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "no-store"
    return response
