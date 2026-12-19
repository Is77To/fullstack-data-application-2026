import hashlib

import pytest

from app.core.security import ALGORITHM, hash_password, verify_password

MOT_DE_PASSE = "correct-horse-battery"


def test_deux_hachages_du_meme_mot_de_passe_sont_differents() -> None:
    assert hash_password(MOT_DE_PASSE) != hash_password(MOT_DE_PASSE)



def test_le_bon_mot_de_passe_est_accepte() -> None:
    assert verify_password(MOT_DE_PASSE, hash_password(MOT_DE_PASSE)) is True


def test_un_mauvais_mot_de_passe_est_refuse() -> None:
    assert verify_password("mauvais-mot-de-passe", hash_password(MOT_DE_PASSE)) is False


@pytest.mark.parametrize(
    "condensat",
    [
        "x",                                    # utilisateur de démo de la séance 4
        "",
        "pbkdf2_sha256$600000$zz$zz",           # hexadécimal invalide
        "pbkdf2_sha256$beaucoup$00$00",         # coût non numérique
        "pbkdf2_sha256$0$00$00",                # coût nul
        "md5$600000$00$00",                     # autre algorithme
        "a$b$c$d$e",                            # trop de parties
    ],
)
def test_un_condensat_malforme_est_refuse_sans_erreur(condensat: str) -> None:
    assert verify_password(MOT_DE_PASSE, condensat) is False


def test_un_condensat_avec_un_autre_cout_reste_verifiable() -> None:
    # Given : un condensat produit avec 1 000 itérations (un « ancien » réglage)
    sel = bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", MOT_DE_PASSE.encode(), sel, 1_000)
    ancien = f"{ALGORITHM}$1000${sel.hex()}${dk.hex()}"

    # When / Then : la vérification relit le coût dans la chaîne
    assert verify_password(MOT_DE_PASSE, ancien) is True
    assert verify_password("mauvais-mot-de-passe", ancien) is False