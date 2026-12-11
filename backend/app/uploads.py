import re

from app.exceptions import APIError


class UploadLimit:
    """Bound the multipart stream, including chunked requests and extra parts."""

    route = re.compile(r"/api/v1/courses/[^/]+/lectures/?")
    multipart_overhead = 64 * 1024

    def __init__(self, app, max_pdf_size: int):
        self.app = app
        self.limit = max_pdf_size + self.multipart_overhead

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] != "http" or scope["method"] != "POST"
            or not self.route.fullmatch(scope["path"])
        ):
            await self.app(scope, receive, send)
            return

        received = 0

        async def bounded_receive():
            nonlocal received
            message = await receive()
            received += len(message.get("body", b""))
            if received > self.limit:
                raise APIError(413, "PDF_TOO_LARGE", "Multipart upload exceeds the size limit.")
            return message

        await self.app(scope, bounded_receive, send)
