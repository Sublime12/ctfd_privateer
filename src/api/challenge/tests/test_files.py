from uuid import UUID

import pytest

import challenge.service as challenge_service
from challenge.models.challenge_file import ChallengeFile
from challenge.service import ChallengeService


class DummyUpload:
    """Objet minimal qui imite UploadFile pour nos tests."""

    def __init__(self, filename: str, content: bytes, content_type: str = "text/plain"):
        self.filename = filename
        self._content = content
        self.content_type = content_type

    async def read(self) -> bytes:
        return self._content


class FakeScalarResult:
    def __init__(self, objs):
        self._objs = list(objs)

    def all(self):
        return self._objs


class FakeResult:
    def __init__(self, objs):
        self._objs = list(objs)

    def scalars(self):
        return FakeScalarResult(self._objs)

    def scalar_one_or_none(self):
        return self._objs[0] if self._objs else None


class FakeDB:
    """Session tres simple en memoire pour eviter la vraie DB."""

    def __init__(self):
        self.files: dict[int, ChallengeFile] = {}
        self._next_id = 1

    async def get(self, model, id_: int):
        # with_challenge() a juste besoin de "quelque chose" de non-None
        class DummyChallenge:
            def __init__(self, id_):
                self.id = id_

        return DummyChallenge(id_)

    def add(self, obj):
        if isinstance(obj, ChallengeFile) and getattr(obj, "id", None) is None:
            obj.id = self._next_id
            self._next_id += 1
        if isinstance(obj, ChallengeFile):
            self.files[obj.id] = obj

    async def delete(self, obj):
        if isinstance(obj, ChallengeFile):
            self.files.pop(obj.id, None)

    async def flush(self):
        pass

    async def commit(self):
        pass

    async def execute(self, stmt):
        # On ne regarde pas le stmt, on retourne simplement tous les fichiers
        return FakeResult(self.files.values())


@pytest.mark.anyio
async def test_upload_files_sanitizes_and_saves(tmp_path, monkeypatch):
    # On force UPLOAD_DIR vers un repertoire temporaire
    monkeypatch.setattr(challenge_service, "UPLOAD_DIR", tmp_path)

    db = FakeDB()
    service = ChallengeService(db)

    upload = DummyUpload(
        filename="../../etc/passwd",
        content=b"secret data",
        content_type="text/plain",
    )

    stored_files = await service.upload_files(cid=1, files=[upload])

    # Un seul fichier cree
    assert len(stored_files) == 1
    f = stored_files[0]

    # Le nom original reste celui fourni (c'est ok)
    assert f.original_name == "../../etc/passwd"

    # Le nom stocke doit etre "uuid_sanitize(filename)"
    # => aucune tentative de traversal dans filename stocke
    assert ".." not in f.filename
    assert "/" not in f.filename
    assert "\\" not in f.filename

    # Le prefixe doit etre un UUID (on teste rapidement)
    prefix, _, _rest = f.filename.partition("_")
    # si ca raise, c'est que ce nest pas un uuid valide
    UUID(prefix)

    # Le fichier existe bien sur le disque, dans tmp_path
    file_path = tmp_path / f.filename
    assert file_path.exists()
    assert file_path.read_bytes() == b"secret data"


def test_sanitize_filename_trims_bad_chars():
    dirty = "../../etc/passwd"
    cleaned = ChallengeService.sanitize_filename(dirty)

    # Pas de / ni de ..
    assert "/" not in cleaned
    assert ".." not in cleaned
    assert cleaned  # non vide

    dirty2 = "mon fichier très (bizarre).pdf"
    cleaned2 = ChallengeService.sanitize_filename(dirty2)

    # Caracteres speciaux remplacés par _
    assert " " not in cleaned2
    assert "(" not in cleaned2
    assert ")" not in cleaned2
    assert cleaned2.endswith(".pdf")


@pytest.mark.anyio
async def test_list_files_returns_files():
    db = FakeDB()
    service = ChallengeService(db)

    f1 = ChallengeFile(
        challenge_id=1,
        filename="f1.txt",
        original_name="f1.txt",
        content_type="text/plain",
        size=3,
    )
    f2 = ChallengeFile(
        challenge_id=1,
        filename="f2.txt",
        original_name="f2.txt",
        content_type="text/plain",
        size=4,
    )

    db.add(f1)
    db.add(f2)

    files = await service.list_files(cid=1)

    assert len(files) == 2
    names = {f.filename for f in files}
    assert {"f1.txt", "f2.txt"} <= names


@pytest.mark.anyio
async def test_delete_file_removes_from_db_and_fs(tmp_path, monkeypatch):
    monkeypatch.setattr(challenge_service, "UPLOAD_DIR", tmp_path)

    db = FakeDB()
    service = ChallengeService(db)

    f = ChallengeFile(
        challenge_id=1,
        filename="to_delete.txt",
        original_name="to_delete.txt",
        content_type="text/plain",
        size=5,
    )
    db.add(f)

    # On cree le fichier physique pour que delete_file tente de le supprimer
    file_path = tmp_path / f.filename
    file_path.write_text("data")
    assert file_path.exists()

    ok = await service.delete_file(fid=f.id)
    assert ok is True

    # Plus dans la "DB" fake
    assert f.id not in db.files

    # Le fichier doit être supprimé du FS
    assert not file_path.exists()
    

