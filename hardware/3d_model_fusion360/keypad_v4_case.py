# keypad_v4_case.py — Fusion 360 skript: krabička pro Macro Keypad V4
# ---------------------------------------------------------------
# Generuje: krabičku (vana + galerie ESP32), nový Kryt klávesnice (91x62x5),
# novou enkodérovou desku (29,5x62x6), vratko DevKitu a referenční těla PCB + DevKit.
# Rozměry odpovídají hardware/3d_model_fusion360/keypad_v4_dimensions.md
# Spuštění: Fusion 360 -> Utilities -> Scripts and Add-Ins -> + -> vybrat tento soubor -> Run
# Jednotky: skript počítá v mm (interně převádí na cm).

import adsk.core
import adsk.fusion
import traceback

MM = 0.1  # cm / mm

# ================= PARAMETRY (mm) =================
# --- Krabička ---
CASE_X1, CASE_X2 = -60.25, 60.25     # vnější obrys X (120,5)
CASE_Y1, CASE_Y2 = -60.4, 34.0       # vnější obrys Y (94,4; galerie na -Y)
CASE_H = 20.0                        # výška stěn
FLOOR_T = 3.0                        # tloušťka dna
WALL = 3.0                           # tloušťka stěn
IN_X1, IN_X2 = CASE_X1 + WALL, CASE_X2 - WALL      # vnitřní prostor X
IN_Y1, IN_Y2 = -57.4, 31.0                         # vnitřní prostor Y
DECK_Y2 = 31.0                                     # zadní hrana paluby (decku)
LIP_NOTCH_X1, LIP_NOTCH_X2 = -54.25, 24.75         # výřez čelního lipu pro PCB
LIP_NOTCH_Z1 = 9.0
USB_X1, USB_X2 = -11.0, 11.0         # výřez USB-C v zadní stěně (na ose X)
USB_Z1, USB_Z2 = 5.0, 15.0

# --- Deska PCB ---
PCB_W, PCB_H, PCB_T = 78.0, 61.5, 1.6
PCB_CX, PCB_CY = -14.75, 0.0         # střed matice na decku (= střed Krytu)
PCB_Z = 9.0                          # spodek PCB (dno 3 + sloupek 6)
PCB_HOLE_D = 2.7                     # M2,5
PCB_HOLE_DX, PCB_HOLE_DY = 35.5, 26.5
MX_PITCH = 19.05

# --- Kryt klávesnice ---
KRYT_W, KRYT_H, KRYT_T = 91.0, 62.0, 5.0
KRYT_X1 = -60.25                     # Kryt: X -60,25..30,75, Y ±31, Z 20..25
KRYT_Z = 20.0
KRYT_OPEN_W, KRYT_OPEN_H = 14.2, 16.2
KRYT_HOLE_D = 3.2                    # M3 skrz
KRYT_HOLE_DX, KRYT_HOLE_DY = 42.5, 28.0

# --- Enkódérová deska ---
ENC_W, ENC_H, ENC_T = 29.5, 62.0, 6.0
ENC_X1 = 30.75                       # X 30,75..60,25, Y ±31, Z 20..26
ENC_Z = 20.0
ENC_OPEN_W, ENC_OPEN_H = 14.2, 26.0
ENC_OPEN_CY = 15.5
ENC_HOLE_D = 3.5
ENC_HOLE_DX, ENC_HOLE_DY1, ENC_HOLE_DY2 = 11.5, 28.0, 6.75

# --- ESP32 DevKit (25,4 x 48,3, USB-C hrana na X=0) ---
DEV_W, DEV_D, DEV_H = 48.3, 25.4, 11.0   # X 0..48,3, Y -57,2..-31,8, Z 3..14
DEV_Y1 = -57.2
DEV_STOP_X1, DEV_STOP_X2 = -4.0, -2.0    # zarážka (konektor USB-C má 0,5 vůle)
DEV_BAR_T = 3.0                          # vratko
DEV_BAR_Z = DEV_H - 0.2                  # spodek vratka = lehce stiskne devkit
DEV_BAR_X1, DEV_BAR_X2 = 47.0, 55.0
DEV_BAR_Y1, DEV_BAR_Y2 = -57.5, -31.5
DEV_CLAMP_X = 52.0
DEV_CLAMP_YS = [-34.0, -55.0]

# --- Sloupky ---
POST_D_M3 = 6.2     # Kryt / enkódérová deska
POST_D_M25 = 5.5    # PCB
POST_D_CLAMP = 6.0  # vratko
INSERT_D_M3 = 4.2   # otvor pro heat-set M3
INSERT_D_M25 = 3.5  # otvor pro heat-set M2,5
INSERT_DEPTH_M3 = 5.0
INSERT_DEPTH_M25 = 4.5


def _pt(x, y, z=0.0):
    return adsk.core.Point3D.create(x * MM, y * MM, z * MM)


def _plane_at(comp, base_plane, z_mm):
    inp = comp.constructionPlanes.createInput()
    inp.setByOffset(base_plane, adsk.core.ValueInput.createByReal(z_mm * MM))
    return comp.constructionPlanes.add(inp)


def _sketch(comp, plane, name):
    sk = comp.sketches.add(plane)
    sk.name = name
    return sk


def _rect(sk, x1, y1, x2, y2):
    sk.sketchCurves.sketchLines.addTwoPointRectangle(_pt(x1, y1), _pt(x2, y2))


def _circles(sk, pts, d):
    for (x, y) in pts:
        sk.sketchCurves.sketchCircles.addByCenterRadius(_pt(x, y), d / 2.0 * MM)


def _all_profiles(sk):
    coll = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        coll.add(sk.profiles.item(i))
    return coll


def _profile_by_area(sk, smallest=True):
    best, best_area = None, None
    for i in range(sk.profiles.count):
        p = sk.profiles.item(i)
        a = p.areaProperties().area
        if best_area is None or (a < best_area if smallest else a > best_area):
            best, best_area = p, a
    return best


def _extrude(comp, profiles, op, dist_mm, name, participants=None, downward=False):
    exts = comp.features.extrudeFeatures
    inp = exts.createInput(profiles, op)
    direction = adsk.fusion.ExtentDirections.NegativeExtentDirection if downward \
        else adsk.fusion.ExtentDirections.PositiveExtentDirection
    inp.setOneSideDistance(direction, adsk.core.ValueInput.createByReal(dist_mm * MM))
    if participants:
        inp.participantBodies = participants
    f = exts.add(inp)
    f.name = name
    return f


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('Skript se musí spustit v design dokumentu.')
            return
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        root = design.rootComponent
        xy = root.xYConstructionPlane

        # ================= 1) KRABIČKA =================
        sk = _sketch(root, xy, 'Krabička: obrys')
        _rect(sk, CASE_X1, CASE_Y1, CASE_X2, CASE_Y2)   # vnější
        _rect(sk, IN_X1, IN_Y1, IN_X2, IN_Y2)           # vnitřní
        ring = _profile_by_area(sk, smallest=True)      # prstenec mezi obdélníky
        coll = adsk.core.ObjectCollection.create()
        coll.add(ring)
        f = _extrude(root, coll, adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                     CASE_H, 'Krabička: stěny')
        krabica = f.bodies.item(0)
        krabica.name = 'Krabička'

        inner = _profile_by_area(sk, smallest=False)    # vnitřek = dno
        coll = adsk.core.ObjectCollection.create()
        coll.add(inner)
        _extrude(root, coll, adsk.fusion.FeatureOperations.JoinFeatureOperation,
                 FLOOR_T, 'Krabička: dno', [krabica])

        # výřez v čelním lipu pro PCB (Y 31..34, Z 9..20)
        p9 = _plane_at(root, xy, LIP_NOTCH_Z1)
        sk = _sketch(root, p9, 'Krabička: výřez lipu pro PCB')
        _rect(sk, LIP_NOTCH_X1, DECK_Y2, LIP_NOTCH_X2, CASE_Y2)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 CASE_H - LIP_NOTCH_Z1, 'Krabička: výřez lipu', [krabica])

        # výřez USB-C v zadní stěně
        p5 = _plane_at(root, xy, USB_Z1)
        sk = _sketch(root, p5, 'Krabička: výřez USB-C')
        _rect(sk, USB_X1, CASE_Y1, USB_X2, CASE_Y1 + WALL)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 USB_Z2 - USB_Z1, 'Krabička: USB-C', [krabica])

        # ================= 2) SLOUPKY =================
        kryt_posts = [(-57.25, 28.0), (-57.25, -28.0), (27.75, 28.0), (27.75, -28.0)]
        enc_posts = [(34.25, 28.0), (34.25, -28.0), (56.75, 28.0), (56.75, -28.0),
                     (34.25, 6.75), (34.25, -6.75), (56.75, 6.75), (56.75, -6.75)]

        p3 = _plane_at(root, xy, FLOOR_T)
        sk = _sketch(root, p3, 'Sloupky M3 (Kryt + enkódéry)')
        _circles(sk, kryt_posts + enc_posts, POST_D_M3)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                 CASE_H - FLOOR_T, 'Sloupky M3', [krabica])

        standoff_posts = [(PCB_CX - PCB_HOLE_DX, PCB_HOLE_DY), (PCB_CX - PCB_HOLE_DX, -PCB_HOLE_DY),
                          (PCB_CX + PCB_HOLE_DX, PCB_HOLE_DY), (PCB_CX + PCB_HOLE_DX, -PCB_HOLE_DY)]
        sk = _sketch(root, p3, 'Sloupky M2,5 (PCB)')
        _circles(sk, standoff_posts, POST_D_M25)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                 PCB_Z - FLOOR_T, 'Sloupky M2,5', [krabica])

        # svorkovací sloupky vratka (nižší, vratko na nich leží)
        clamp_posts = [(DEV_CLAMP_X, y) for y in DEV_CLAMP_YS]
        sk = _sketch(root, p3, 'Sloupky vratka')
        _circles(sk, clamp_posts, POST_D_CLAMP)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                 DEV_BAR_Z - FLOOR_T, 'Sloupky vratka', [krabica])

        # zarážka DevKitu (přes celou hloubku galerie)
        sk = _sketch(root, p3, 'Zarážka DevKit')
        _rect(sk, DEV_STOP_X1, IN_Y1, DEV_STOP_X2, DECK_Y2)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.JoinFeatureOperation,
                 3.0, 'Zarážka DevKit', [krabica])

        # ================= 3) VLOŽKY (heat-set) =================
        ptop = _plane_at(root, xy, CASE_H)
        sk = _sketch(root, ptop, 'Vložky M3 do sloupků')
        _circles(sk, kryt_posts + enc_posts, INSERT_D_M3)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 INSERT_DEPTH_M3, 'Vložky M3', [krabica], downward=True)

        ppcbtop = _plane_at(root, xy, PCB_Z)
        sk = _sketch(root, ppcbtop, 'Vložky M2,5 do sloupků')
        _circles(sk, standoff_posts, INSERT_D_M25)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 INSERT_DEPTH_M25, 'Vložky M2,5', [krabica], downward=True)

        pbar = _plane_at(root, xy, DEV_BAR_Z)
        sk = _sketch(root, pbar, 'Vložky M3 do sloupků vratka')
        _circles(sk, clamp_posts, INSERT_D_M3)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 INSERT_DEPTH_M3, 'Vložky vratka', [krabica], downward=True)

        # ================= 4) KRYT (nový) =================
        kryt_x2 = KRYT_X1 + KRYT_W
        pk = _plane_at(root, xy, KRYT_Z)
        sk = _sketch(root, pk, 'Kryt: obrys')
        _rect(sk, KRYT_X1, -KRYT_H / 2, kryt_x2, KRYT_H / 2)
        f = _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                     KRYT_T, 'Kryt: deska')
        kryt = f.bodies.item(0)
        kryt.name = 'Kryt klávesnice (nový)'

        kryt_cx = (KRYT_X1 + kryt_x2) / 2.0
        pktop = _plane_at(root, xy, KRYT_Z + KRYT_T)
        sk = _sketch(root, pktop, 'Kryt: 12 výřezů kláves')
        for row in (0.0, MX_PITCH, -MX_PITCH):
            for col in (-28.575, -9.525, 9.525, 28.575):
                cx, cy = kryt_cx + col, row
                _rect(sk, cx - KRYT_OPEN_W / 2, cy - KRYT_OPEN_H / 2,
                      cx + KRYT_OPEN_W / 2, cy + KRYT_OPEN_H / 2)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 KRYT_T, 'Kryt: výřezy kláves', [kryt], downward=True)

        sk = _sketch(root, pktop, 'Kryt: 4 montážní otvory')
        _circles(sk, [(kryt_cx - KRYT_HOLE_DX, KRYT_HOLE_DY), (kryt_cx - KRYT_HOLE_DX, -KRYT_HOLE_DY),
                      (kryt_cx + KRYT_HOLE_DX, KRYT_HOLE_DY), (kryt_cx + KRYT_HOLE_DX, -KRYT_HOLE_DY)],
                 KRYT_HOLE_D)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 KRYT_T, 'Kryt: montážní otvory', [kryt], downward=True)

        # ================= 5) ENKÓDÉROVÁ DESKA (nová) =================
        enc_x2 = ENC_X1 + ENC_W
        pe = _plane_at(root, xy, ENC_Z)
        sk = _sketch(root, pe, 'Enkódérová deska: obrys')
        _rect(sk, ENC_X1, -ENC_H / 2, enc_x2, ENC_H / 2)
        f = _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                     ENC_T, 'Enkódérová deska: tělo')
        enc = f.bodies.item(0)
        enc.name = 'Enkódérová deska (nová)'

        enc_cx = (ENC_X1 + enc_x2) / 2.0
        petop = _plane_at(root, xy, ENC_Z + ENC_T)
        sk = _sketch(root, petop, 'Enkódérová deska: 2 výřezy na těla')
        for cy in (ENC_OPEN_CY, -ENC_OPEN_CY):
            _rect(sk, enc_cx - ENC_OPEN_W / 2, cy - ENC_OPEN_H / 2,
                  enc_cx + ENC_OPEN_W / 2, cy + ENC_OPEN_H / 2)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 ENC_T, 'Enkódérová deska: výřezy', [enc], downward=True)

        sk = _sketch(root, petop, 'Enkódérová deska: 8 šroubových otvorů')
        enc_holes = []
        for dy in (ENC_HOLE_DY1, ENC_HOLE_DY2, -ENC_HOLE_DY2, -ENC_HOLE_DY1):
            enc_holes.append((enc_cx - ENC_HOLE_DX, dy))
            enc_holes.append((enc_cx + ENC_HOLE_DX, dy))
        _circles(sk, enc_holes, ENC_HOLE_D)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 ENC_T, 'Enkódérová deska: otvory', [enc], downward=True)

        # ================= 6) VRATKO DEVKITU =================
        sk = _sketch(root, pbar, 'Vratko DevKit: obrys')
        _rect(sk, DEV_BAR_X1, DEV_BAR_Y1, DEV_BAR_X2, DEV_BAR_Y2)
        f = _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                     DEV_BAR_T, 'Vratko: tělo')
        bar = f.bodies.item(0)
        bar.name = 'Vratko DevKit (tisknout zvlášť)'
        pbtop = _plane_at(root, xy, DEV_BAR_Z + DEV_BAR_T)
        sk = _sketch(root, pbtop, 'Vratko: otvory M3')
        _circles(sk, clamp_posts, 3.4)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 DEV_BAR_T, 'Vratko: otvory', [bar], downward=True)

        # ================= 7) REFERENČNÍ TĚLA =================
        ppcd = _plane_at(root, xy, PCB_Z)
        sk = _sketch(root, ppcd, 'PCB (referenční): obrys')
        _rect(sk, PCB_CX - PCB_W / 2, PCB_CY - PCB_H / 2, PCB_CX + PCB_W / 2, PCB_CY + PCB_H / 2)
        f = _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                     PCB_T, 'PCB: tělo')
        pcb = f.bodies.item(0)
        pcb.name = 'PCB 78x61,5 (referenční)'
        sk = _sketch(root, ppcbtop, 'PCB: díry')
        stem = []
        for row in (0.0, MX_PITCH, -MX_PITCH):
            for col in (-28.575, -9.525, 9.525, 28.575):
                stem.append((PCB_CX + col, PCB_CY + row))
        _circles(sk, stem, 4.0)
        _circles(sk, standoff_posts, PCB_HOLE_D)
        _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.CutFeatureOperation,
                 PCB_T, 'PCB: díry', [pcb], downward=True)

        pdv = _plane_at(root, xy, FLOOR_T)
        sk = _sketch(root, pdv, 'ESP32 DevKit (referenční)')
        _rect(sk, 0.0, DEV_Y1, DEV_W, DEV_Y1 + DEV_D)
        f = _extrude(root, _all_profiles(sk), adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
                     DEV_H, 'ESP32 DevKit: tělo')
        f.bodies.item(0).name = 'ESP32 DevKit 48,3x25,4 (referenční)'

        app.activeViewport.fit()
        ui.messageBox(
            'Hotovo: Krabička (120,5 x 94,4 x 20), Kryt (91x62x5), Enkódérová deska (29,5x62x6),\n'
            'Vratko DevKit + referenční těla PCB a DevKit.\n\n'
            'Heat-set vložky: 14x M3 (Ø4,2), 4x M2,5 (Ø3,5).\n'
            'Šrouby: M3 do Krytu/enkódérové desky, M2,5 do PCB, M3x10 do vratka.\n'
            'Detaily: keypad_v4_dimensions.md')
    except:
        if ui:
            ui.messageBox('Selhalo:\n{}'.format(traceback.format_exc()))
