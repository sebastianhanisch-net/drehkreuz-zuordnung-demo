"""Presets (Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen) und Permalink (nur Werte aus der Auswahl)."""

import pytest

import dzo_constants as C
import dzo_evaluation as ev
import dzo_presets as P


def test_jedes_preset_hat_einen_hilfetext_und_nur_bekannte_regler():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.SETTING_SPECS), name
        assert C.PRESET_HELP[name]


def test_presetwerte_liegen_in_der_auswahl_des_reglers():
    for name, preset in C.PRESETS.items():
        for key, wert in preset.items():
            assert wert in P.SETTING_SPECS[key].options, (name, key, wert)


def test_standard_preset_ist_das_erste_und_gleich_den_standardeinstellungen():
    erstes = next(iter(C.PRESETS))
    assert C.PRESETS[erstes] == {}
    assert all(P.preset_wert(erstes, k) == spec.default for k, spec in P.SETTING_SPECS.items())


def test_kein_preset_gleicht_einem_anderen_in_allen_reglern():
    vollstaendig = [tuple(P.preset_wert(n, k) for k in P.SETTING_SPECS) for n in C.PRESETS]
    assert len(set(vollstaendig)) == len(vollstaendig)


def test_standardwerte_liegen_in_der_auswahl_und_s_werte_gleich_dem_raster_der_auswertung():
    for key, spec in P.SETTING_SPECS.items():
        assert spec.default in spec.options, key
    assert C.S_WERTE == ev.S_WERTE and C.SEEDS_HAUPT == tuple(range(12200, 12208)) and C.SEEDS_BESTAETIGUNG == tuple(range(12210, 12218))


def test_regler_der_seitenleiste_decken_sich_mit_den_zahlenreglern_der_auswahl():
    assert P.bounds("q_regler") == (1, 4) and P.bounds("r_regler") == (16, 32) and P.bounds("seeds_regler") == (2, 8)


@pytest.mark.parametrize("key, text, erwartet", [
    ("s_regler", "0.4", 0.4), ("s_regler", "0.5", None), ("s_regler", "abc", None), ("q_regler", "3", 3), ("q_regler", "9", None),
    ("zaehlgrenze_regler", "inf", "inf"), ("zaehlgrenze_regler", "5", None), ("paar_regler", "12/36", "12/36"), ("regime_regler", "X", None),
])
def test_permalink_uebernimmt_nur_gueltige_werte(key, text, erwartet):
    assert P.parse_wert(P.SETTING_SPECS[key], text) == erwartet


def test_url_parameter_sind_eindeutig():
    parameter = [spec.url_param for spec in P.SETTING_SPECS.values()]
    assert len(set(parameter)) == len(parameter)


def test_zaehlgrenzen_paare_und_anteile_der_auswahl_stimmen_mit_den_tabellen_ueberein():
    assert set(C.ZAEHLGRENZEN) == set(C.ZAEHLGRENZE_NAMEN) == set(P.SETTING_SPECS["zaehlgrenze_regler"].options)
    assert set(C.PAARE) == set(P.SETTING_SPECS["paar_regler"].options) and set(C.ANTEILE5) == set(P.SETTING_SPECS["anteil5_regler"].options)
    assert all(abs(sum(a) - 1.0) < 1e-12 for a in C.ANTEILE5.values())
    assert all(sum(p) == 48 for p in C.PAARE.values())
    assert set(C.REGEL_NAMEN) == set(P.SETTING_SPECS["regel_regler"].options)
