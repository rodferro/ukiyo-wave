"""Restrained palettes modelled on pigments used in ukiyo-e and Rinpa work:
Prussian blue (bero-ai), indigo (ai), gofun-like ivory, sumi ink, beni, gold."""


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))


_P = {
    "edo": dict(paper="#efe5cc", sky_top="#c7bb9d", sky_bot="#efe3c6", deep="#1d3956",
                mid="#3b6890", light="#97b9cc", pale="#d3dfdc", foam="#f5efdf",
                ink="#15233a", accent="#c4553b", land="#7d8a7a", mist="#f2ead6"),
    "hiroshige": dict(paper="#f0e6cf", sky_top="#2b5a86", sky_bot="#efe6cf", deep="#183f63",
                      mid="#2f7192", light="#7fb7bd", pale="#cfe2db", foam="#f6f1e2",
                      ink="#122238", accent="#b9473a", land="#5b7468", mist="#f3ecd9"),
    "storm": dict(paper="#e8e2d2", sky_top="#6f7579", sky_bot="#cdc9bb", deep="#192a3a",
                  mid="#36526a", light="#8ba1a9", pale="#c4cfcc", foam="#eee9da",
                  ink="#111c28", accent="#8e5a46", land="#4f5a58", mist="#dcd8cb"),
    "korin": dict(paper="#d6b25c", sky_top="#cfa94f", sky_bot="#dcba68", deep="#1c3354",
                  mid="#2f5d88", light="#e9dfc4", pale="#b9c8c4", foam="#efe6cd",
                  ink="#17202d", accent="#a8432f", land="#6f6a3e", mist="#e3c77d"),
    "hasui": dict(paper="#ede3cd", sky_top="#2c486a", sky_bot="#e9c9a0", deep="#1f3d5a",
                  mid="#486d8c", light="#9ab3c3", pale="#cbd6d6", foam="#f3ecda",
                  ink="#16253a", accent="#d9a35a", land="#3a4c5c", mist="#e6d9c2"),
    "night": dict(paper="#e9e1cc", sky_top="#121d33", sky_bot="#3b5678", deep="#101f33",
                  mid="#29466a", light="#7f9bb5", pale="#b8c6cf", foam="#ece6d2",
                  ink="#0b1422", accent="#f0e4c0", land="#1d2a3c", mist="#5b7090"),
    "sekka": dict(paper="#eee5cd", sky_top="#e6dcc2", sky_bot="#efe6cf", deep="#21477f",
                  mid="#2e8b86", light="#9fcfc2", pale="#d6e6dc", foam="#f6f0de",
                  ink="#1a2438", accent="#cf9d38", land="#8a9a6a", mist="#f2ead5"),
    "sumi": dict(paper="#ece6d6", sky_top="#d9d3c3", sky_bot="#efe9da", deep="#26282b",
                 mid="#5a5d60", light="#a9aba8", pale="#d2d1ca", foam="#f4f0e4",
                 ink="#151617", accent="#a3412f", land="#7a7a72", mist="#efe9db"),
}

PALETTES = {k: {n: hx(v) for n, v in d.items()} for k, d in _P.items()}


def get(name):
    return dict(PALETTES.get(name, PALETTES["edo"]))
