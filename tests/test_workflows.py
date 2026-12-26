from io import BytesIO

import httpx
import pytest
from PIL import Image
from pydantic import SecretStr
from sqlalchemy import event, func, select

from app.core.Enums import UserRole
from app.core.config import settings
from app.core.security import hash_password
from app.modules.Historique.models import HistoriqueLivraison
from app.modules.auth.models import User
from app.modules.colis.models import Colis
from app.modules.destinataires.models import Destinataire
from app.modules.expediteurs.models import ClientExpediteur
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

PASSWORD = "test-only-phrase-2026"
CONTACT = {
    "nom": "Amrani", "prenom": "Lina", "telephone": "0600000000",
    "adresse": "Rue de test", "email": "lina@example.com",
}


@pytest.fixture(scope="session")
def hashed():
    return hash_password(PASSWORD)


def login(client, email, password=PASSWORD):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def actors(client, db_session, hashed):
    casablanca = Zone(nom="Casablanca", code_postal="20000")
    rabat = Zone(nom="Rabat", code_postal="10000")
    sender = ClientExpediteur(**CONTACT)
    other_sender = ClientExpediteur(**(CONTACT | {"email": "other@example.com"}))
    db_session.add_all([casablanca, rabat, sender, other_sender])
    db_session.flush()
    contact = Destinataire(**CONTACT, owner_id=sender.id)
    drivers = [Livreur(nom=f"Livreur {i}", prenom="Nour", telephone="0600000000", vehicule="Fourgon",
                       zone_id=zone.id) for i, zone in enumerate((casablanca, casablanca, rabat))]
    db_session.add_all([contact, *drivers])
    db_session.flush()
    specs = {
        "manager": (UserRole.GESTIONNAIRE, {}),
        "sender": (UserRole.CLIENT, {"client_expediteur_id": sender.id}),
        "outsider": (UserRole.CLIENT, {"client_expediteur_id": other_sender.id}),
        "courier": (UserRole.LIVREUR, {"livreur_id": drivers[0].id}),
        "replacement": (UserRole.LIVREUR, {"livreur_id": drivers[1].id}),
        "wrong_zone": (UserRole.LIVREUR, {"livreur_id": drivers[2].id}),
    }
    for key, (role, links) in specs.items():
        db_session.add(User(email=f"{key}@example.com", hashed_password=hashed, role=role, **links))
    db_session.commit()
    return {
        "headers": {key: login(client, f"{key}@example.com") for key in specs},
        "sender": sender.id, "contact": contact.id, "zones": [casablanca.id, rabat.id],
        "drivers": [driver.id for driver in drivers],
    }


def parcel_payload(actors, **changes):
    return {
        "description": "Pièces de rechange", "poids": "1.25", "ville_destination": "Casablanca",
        "destinataire_id": actors["contact"], "zone_id": actors["zones"][0],
    } | changes


def create_colis(client, actors, **changes):
    response = client.post("/api/colis/", json=parcel_payload(actors, **changes),
                           headers=actors["headers"]["sender"])
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.auth
def test_login_validation_and_manager_provisioning(client, actors, db_session):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer invalid"}).status_code == 401
    rejected = client.post("/api/auth/login", json={"email": "manager@example.com", "password": "invalid"})
    assert rejected.status_code == 401
    session = client.get("/api/auth/me", headers=actors["headers"]["manager"])
    assert session.json()["role"] == "gestionnaire"
    assert "hashed_password" not in session.json()

    profile = ClientExpediteur(**(CONTACT | {"email": "new@example.com"}))
    db_session.add(profile)
    db_session.commit()
    account = {"email": "New.Account@example.com", "password": PASSWORD, "role": "client",
               "client_expediteur_id": profile.id}
    assert client.post("/api/auth/register", json=account).status_code == 401
    assert client.post("/api/auth/register", json=account, headers=actors["headers"]["sender"]).status_code == 403
    manager = actors["headers"]["manager"]
    registered = client.post("/api/auth/register", json=account, headers=manager)
    assert registered.status_code == 201, registered.text
    assert registered.json()["email"] == "new.account@example.com"
    assert client.get("/api/auth/me", headers=login(client, "NEW.ACCOUNT@example.com")).status_code == 200
    assert client.post("/api/auth/register", json=account, headers=manager).status_code == 409


@pytest.mark.integration
@pytest.mark.parametrize(("name", "payload"), [
    ("zones", {"nom": "Tanger", "code_postal": "90000"}),
    ("livreurs", {"nom": "Benali", "prenom": "Aya", "telephone": "0600000000", "vehicule": "Fourgon"}),
    ("clients", CONTACT | {"email": "tanger@example.com"}),
    ("destinataires", CONTACT | {"email": "reception@example.com"}),
])
def test_referential_crud(client, actors, name, payload):
    if name == "livreurs":
        payload = payload | {"zone_id": actors["zones"][0]}
    manager = actors["headers"]["manager"]
    path = f"/api/{name}/"
    assert client.post(path, json=payload, headers=actors["headers"]["courier"]).status_code == 403
    created = client.post(path, json=payload, headers=manager)
    assert created.status_code == 201, created.text
    route = path + str(created.json()["id"])
    assert client.get(route, headers=manager).json()["nom"] == payload["nom"]
    found = client.get(path, params={"q": payload["nom"], "limit": 1, "sort": "nom"}, headers=manager)
    assert int(found.headers["X-Total-Count"]) >= 1
    assert len(found.json()) == 1
    updated = client.put(route, json=payload | {"nom": "Modifié"}, headers=manager)
    assert updated.json()["nom"] == "Modifié"
    assert client.delete(route, headers=manager).status_code == 204
    assert client.get(route, headers=manager).status_code == 404


@pytest.mark.integration
def test_colis_complete_lifecycle_and_private_proof(client, actors):
    h = actors["headers"]
    created = create_colis(client, actors)
    assert created["Status"] == "cree"
    assert created["NumeroSuivi"].startswith("SL-")
    root = f"/api/colis/{created['id']}"
    assert client.post("/api/colis/", json=parcel_payload(actors, status="livre"), headers=h["sender"]).status_code == 400
    assert client.get(root, headers=h["outsider"]).status_code == 404
    assert client.get(root, headers=h["courier"]).status_code == 404
    assert client.post(root + "/historique", json={"statut": "collecte"}, headers=h["sender"]).status_code == 403
    assert client.patch(root + "/statut", json={"statut": "collecte"}, headers=h["manager"]).status_code == 409
    assert client.patch(root + "/assignation", json={"livreur_id": actors["drivers"][2]}, headers=h["manager"]).status_code == 409
    assert client.patch(root + "/assignation", json={"livreur_id": actors["drivers"][0]}, headers=h["manager"]).status_code == 200
    assert client.get(root, headers=h["courier"]).status_code == 200
    assert client.patch(root + "/statut", json={"statut": "livre"}, headers=h["courier"]).status_code == 400

    image = BytesIO()
    Image.new("RGB", (12, 8), "white").save(image, "PNG")
    good_file = {"fichier": ("signature.png", image.getvalue(), "image/png")}
    assert client.post(root + "/preuve", files=good_file, headers=h["courier"]).status_code == 409
    collected = client.post(root + "/historique", json={"statut": "collecte", "commentaire": "Collecté"},
                            headers=h["courier"])
    assert collected.status_code == 201, collected.text
    assert client.get(f"/api/historique/{collected.json()['id']}", headers=h["outsider"]).status_code == 404
    assert client.patch(root + "/assignation", json={"livreur_id": actors["drivers"][1]}, headers=h["manager"]).status_code == 200
    assert client.patch(root + "/statut", json={"statut": "enstock"}, headers=h["courier"]).status_code == 404
    for status in ("enstock", "entransit", "livre"):
        result = client.patch(root + "/statut", json={"statut": status}, headers=h["replacement"])
        assert result.status_code == 200, result.text

    bad_file = {"fichier": ("signature.png", b"not a PNG", "image/png")}
    assert client.post(root + "/preuve", files=bad_file, headers=h["replacement"]).status_code == 422
    assert client.post(root + "/preuve", files=good_file, headers=h["replacement"]).status_code == 201
    assert client.get(root + "/preuve", headers=h["outsider"]).status_code == 404
    downloaded = client.get(root + "/preuve", headers=h["sender"])
    assert downloaded.content == image.getvalue()
    assert downloaded.headers["content-disposition"].startswith("attachment")
    assert client.post(root + "/preuve", files=good_file, headers=h["replacement"]).status_code == 409
    assert client.delete(root, headers=h["manager"]).status_code == 409

    history = client.get(root + "/historique", headers=h["sender"]).json()
    assert [row["statut"] for row in history] == ["cree", "collecte", "enstock", "entransit", "livre"]
    public = client.get(f"/api/suivi/{created['NumeroSuivi']}").json()
    assert set(public) == {"numero_suivi", "statut", "historique"}
    assert set(public["historique"][0]) == {"statut", "date_changement"}
    assert public["statut"] == "livre"


@pytest.mark.integration
def test_scoped_list_search_sort_and_priority(client, actors):
    h = actors["headers"]
    first = create_colis(client, actors, ville_destination="Tanger", priorite="haute")
    second = create_colis(client, actors, ville_destination="Agadir")
    assert first["NumeroSuivi"] != second["NumeroSuivi"]
    assert client.get("/api/colis/", headers=h["outsider"]).json() == []
    assert client.get("/api/colis/", headers=h["courier"]).json() == []
    assert client.patch(f"/api/colis/{second['id']}/priorite", json={"priorite": "basse"}, headers=h["manager"]).status_code == 200
    path = "/api/colis/"
    params = {"sort": "ville", "order": "asc", "limit": 1}
    result = client.get(path, params=params, headers=h["sender"])
    assert result.headers["X-Total-Count"] == "2"
    assert [row["id"] for row in result.json()] == [second["id"]]
    result = client.get(path, params=params | {"skip": 1}, headers=h["sender"])
    assert [row["id"] for row in result.json()] == [first["id"]]
    result = client.get(path, params={"q": "rechange", "ville": "TAN", "priorite": "haute", "statut": "cree"}, headers=h["sender"])
    assert [row["id"] for row in result.json()] == [first["id"]]
    assert client.get(path, params={"sort": "unexpected"}, headers=h["sender"]).status_code == 422
    assert client.get(path + "statistiques", headers=h["sender"]).status_code == 403
    assert client.get(path + "statistiques", headers=h["manager"]).json()["total"] == 2


@pytest.mark.auth
def test_client_recipient_scope(client, actors):
    h = actors["headers"]
    path = f"/api/destinataires/{actors['contact']}"
    assert client.get(path, headers=h["outsider"]).status_code == 404
    assert client.get("/api/destinataires/", headers=h["outsider"]).json() == []
    assert client.get(path, headers=h["sender"]).status_code == 200
    assert client.post("/api/colis/", json=parcel_payload(actors), headers=h["outsider"]).status_code == 404
    own = client.post("/api/destinataires/", json=CONTACT, headers=h["sender"])
    assert own.status_code == 201 and own.json()["owner_id"] == actors["sender"]


@pytest.mark.integration
def test_transaction_rolls_back_parcel_and_history(client, actors, db_session):
    def fail_event(*_args):
        raise RuntimeError("simulated history persistence error")

    event.listen(HistoriqueLivraison, "before_insert", fail_event)
    try:
        with pytest.raises(RuntimeError, match="simulated history"):
            create_colis(client, actors)
    finally:
        event.remove(HistoriqueLivraison, "before_insert", fail_event)
    assert db_session.scalar(select(func.count()).select_from(Colis)) == 0
    assert db_session.scalar(select(func.count()).select_from(HistoriqueLivraison)) == 0


@pytest.mark.integration
def test_groq_http_contract_and_errors(client, actors, monkeypatch):
    colis = create_colis(client, actors)
    route = f"/api/ai/colis/{colis['id']}/ask"
    h = actors["headers"]
    monkeypatch.setattr(settings, "GROQ_API_KEY", SecretStr("fake-for-test"))
    calls = []

    def remote(url, **kwargs):
        calls.append(kwargs["json"]["messages"])
        return httpx.Response(200, json={"choices": [{"message": {"content": "Colis créé."}}]},
                              request=httpx.Request("POST", url))

    monkeypatch.setattr("app.modules.ai.groq_client.httpx.post", remote)
    assert client.post(route, json={"question": "Quel est le statut ?"}, headers=h["outsider"]).status_code == 404
    assert not calls
    success = client.post(route, json={"question": "Quel est le statut ?"}, headers=h["sender"])
    assert success.json() == {"answer": "Colis créé.", "colis_id": colis["id"]}
    assert "password" not in str(calls)
    assert colis["NumeroSuivi"] in calls[0][1]["content"]

    def timeout(*_a, **_kw):
        raise httpx.ReadTimeout("external timeout")
    monkeypatch.setattr("app.modules.ai.groq_client.httpx.post", timeout)
    assert client.post(route, json={"question": "Quel est le statut ?"}, headers=h["sender"]).status_code == 503
