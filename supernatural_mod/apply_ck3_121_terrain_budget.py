#!/usr/bin/env python3
"""
Supernatural -- the CK3 1.21 modifier budget.  Run from the mod root:   py apply_ck3_121_terrain_budget.py

Why: CK3 reserves room for 8192 modifier types. Every terrain type generates ~30 of them in 1.21 (25 in 1.20), and
Witchcraft defines 141 "fake" terrains (common/terrain_types/00_terrains_magicc.txt) only so that a trait or modifier
can show a line such as "Unlocks Arcane Focus for Witches" (<name>_terrain_cancel_negative_supply = yes) or "Fire: +3"
(<name>_terrain_advantage = 3). That is ~4,200 modifier types, and the 2.41 boot log showed
"Modifier definitions are full at 8192". No province has these terrains, so none of their modifiers does anything.

What this does (idempotent; a second run changes nothing):
  1. DEAD: drops the fake terrains whose modifiers are used nowhere in script (only in comments or as loc text).
     Their loc keys stay, because the text is still pasted elsewhere as $key$.
  2. MOVES: a fake terrain used only for its _advantage line still owns an unused _cancel_negative_supply slot.
     A yes/no line from a terrain that has nothing else is moved into that slot (same loc text, same format, a new
     key name), and the emptied terrain is dropped. Each move is paired by family where one exists.
  3. COMPACT (added in 2.44): a kept terrain also owns three number slots nothing used (_min_combat_roll,
     _max_combat_roll, _attrition_mult). A yes/no line from a terrain that has nothing else is carried on one of them:
     `<old>_terrain_cancel_negative_supply = yes` becomes `<kept>_terrain_<slot> = 1`. Its format hides the number
     (text format spn_mod_hide, one pixel high, in gui/preload/zz_spn_textformatting.gui) and writes the game's own
     word for Yes after it, so the line reads "Unlocks X: Yes" as before. The text is not copied: the new key's
     localization is `$<old key>$`, in localization/<language>/zz_spn_terrain_budget_l_<language>.yml, which this
     script writes together with common/modifier_definition_formats/zz_spn_terrain_budget.txt. No existing
     localization file is touched by this step. Only `key = yes` lines are renamed: a static modifier, a tooltip
     or a variable that merely shares a key's name is left alone, and so is the old localization key.
     Seven fake terrains have names that do not end in _terrain (their keys are <name>_cancel_negative_supply):
     one was dead and five were yes/no-only, and they are handled the same way (DEAD_ODD, COMPACT_ODD).
     2.43 had 108 fake terrains (3,132 modifier types); after this step 28 are left (812).
     Before anything is written the script checks that the terrain and format files balance their braces, and it
     says so if the text format spn_mod_hide is missing, because without it every carried line would show a "1".
Code is renamed outside comments; localization only at keys and $key$ references (Russian text untouched).
Added in Supernatural 2.41; step 3 in 2.44. Standard library only. After merging a new Witchcraft version, run it again.
"""
import os, re

DEAD = ['alchemy_archmage', 'custom_spell', 'demon_domination', 'domination_range', 'immortality', 'immune_for_illness',
        'legendary_mage', 'mage_magic_research', 'magic_pen', 'magic_pro', 'master_defence', 'md_demon_damage',
        'md_demon_pc', 'md_doom_spell2', 'md_doom_spell3', 'md_doom_spell', 'md_power_clash2', 'md_power_clash',
        'necromancer2_special1', 'wc_allows_raiding', 'wh2_eso']
# source yes/no terrain -> terrain that keeps its _advantage line and lends its free yes/no slot
MOVES = [
    ('blackgrimoire_study', 'blackgrimoire_demonology'),
    ('crown2', 'corruption_chance'),
    ('combat_spells', 'e_endurance'),
    ('demon_firestorm', 'e_fire'),
    ('mage_countering_spec1', 'e_kinetic'),
    ('necromancer2_special2', 'e_necrotic2'),
    ('mr_curse_expert_spec1', 'e_necrotic'),
    ('demon_power_strike', 'e_power'),
    ('mage_alchemy4', 'mage_alchemy'),
    ('valuable_magic_component', 'mage_alchemy2'),
    ('mage_summit_enables', 'mage_summit_discount'),
    ('mc_black_mage_special2', 'magic_epic_cooldown'),
    ('true_source', 'magic_gain'),
    ('mage_house_learn', 'mr_add_option'),
    ('legendary_mage2', 'mr_progress_boost'),
    ('mage_alchemy3', 'spec_master_alteration'),
    ('source4B', 'true3_source'),
    ('ultimate_spell_control', 'ultimate_spell_bonus'),
    ('search_artifacts', 'wc_enemy_steal_artifact'),
]
# yes/no terrain -> (kept terrain, the number slot that now carries the line, 'bad' if the old line was red)
COMPACT = [
    ('wh_spec1', 'hells_scepter1', 'attrition_mult', 'good'),
    ('wh_spec2', 'corruption_chance', 'min_combat_roll', 'good'),
    ('wh_spec3', 'corruption_chance', 'max_combat_roll', 'good'),
    ('wh_spec_BH', 'corruption_chance', 'attrition_mult', 'good'),
    ('cgm_spec_1', 'magic_epic_cooldown', 'max_combat_roll', 'good'),
    ('cgm_spec_2', 'magic_epic_cooldown', 'attrition_mult', 'good'),
    ('cgm_spec_3', 'blackgrimoire_demonology', 'min_combat_roll', 'good'),
    ('cgm_spec_4', 'blackgrimoire_demonology', 'max_combat_roll', 'good'),
    ('arcane', 'blackgrimoire_demonology', 'attrition_mult', 'good'),
    ('teach_sorcery', 'mage_summit_discount', 'attrition_mult', 'good'),
    ('yaga_curse', 'yaga_witch_house2', 'min_combat_roll', 'good'),
    ('yaga_childs', 'yaga_witch_house2', 'max_combat_roll', 'good'),
    ('yaga_childs2', 'yaga_witch_house2', 'attrition_mult', 'good'),
    ('yaga_witch_house', 'true2_source', 'min_combat_roll', 'good'),
    ('demon_army', 'true2_source', 'max_combat_roll', 'good'),
    ('hells_scepter2', 'hells_scepter1', 'min_combat_roll', 'good'),
    ('hells_scepter4', 'hells_scepter1', 'max_combat_roll', 'good'),
    ('mind_scan', 'true2_source', 'attrition_mult', 'good'),
    ('mind_scan_range', 'true3_source', 'min_combat_roll', 'good'),
    ('source4', 'true3_source', 'max_combat_roll', 'bad'),
    ('crown1', 'true3_source', 'attrition_mult', 'good'),
    ('crown3', 'cyrographer', 'min_combat_roll', 'good'),
    ('crown4', 'cyrographer', 'max_combat_roll', 'good'),
    ('dark_champion_train', 'cyrographer', 'attrition_mult', 'good'),
    ('dark_champion_special', 'magic_catalyst', 'min_combat_roll', 'good'),
    ('summoning_demonology', 'magic_catalyst', 'max_combat_roll', 'good'),
    ('summoning_demonology2', 'magic_catalyst', 'attrition_mult', 'good'),
    ('summoning_demonology3', 'mage_alchemy', 'min_combat_roll', 'good'),
    ('mage_summit_excluded', 'mage_summit_discount', 'min_combat_roll', 'bad'),
    ('triangulation', 'mage_alchemy', 'max_combat_roll', 'good'),
    ('darkblade', 'mage_alchemy', 'attrition_mult', 'good'),
    ('reduce_eruption', 'mage_alchemy2', 'min_combat_roll', 'good'),
    ('source3', 'mage_alchemy2', 'max_combat_roll', 'good'),
    ('metamagic_source', 'mage_alchemy2', 'attrition_mult', 'good'),
    ('mind_scan_cost', 'ultimate_spell_bonus', 'min_combat_roll', 'good'),
    ('fortune_tellers_components', 'ultimate_spell_bonus', 'max_combat_roll', 'good'),
    ('rol_special1', 'ultimate_spell_bonus', 'attrition_mult', 'good'),
    ('rol_special2', 'e_power', 'min_combat_roll', 'good'),
    ('demon0', 'e_power', 'max_combat_roll', 'good'),
    ('mage_duel', 'mage_summit_discount', 'max_combat_roll', 'good'),
    ('singularity_duels', 'e_power', 'attrition_mult', 'good'),
    ('undetectable_spells', 'e_fire', 'min_combat_roll', 'good'),
    ('immunity_curse', 'e_fire', 'max_combat_roll', 'good'),
    ('immunity_curse2', 'e_fire', 'attrition_mult', 'good'),
    ('immunity_curse3', 'e_kinetic', 'min_combat_roll', 'good'),
    ('immunity_domination', 'e_kinetic', 'max_combat_roll', 'good'),
    ('immunity_mind_scan', 'e_kinetic', 'attrition_mult', 'good'),
    ('immunity_banish', 'e_necrotic', 'min_combat_roll', 'good'),
    ('immunity_death_wish', 'e_necrotic', 'max_combat_roll', 'good'),
    ('immunity_antimagic_seal', 'e_necrotic', 'attrition_mult', 'good'),
    ('magic_orb3', 'magic_gain', 'min_combat_roll', 'good'),
    ('succubus', 'e_necrotic2', 'min_combat_roll', 'good'),
    ('demon1', 'e_necrotic2', 'max_combat_roll', 'good'),
    ('demon2a', 'e_necrotic2', 'attrition_mult', 'good'),
    ('demon_courtier', 'e_shadow', 'min_combat_roll', 'good'),
    ('cm_task_1', 'e_shadow', 'max_combat_roll', 'good'),
    ('cm_task_2', 'e_shadow', 'attrition_mult', 'good'),
    ('mc_archmage_special1', 'e_endurance', 'min_combat_roll', 'good'),
    ('mc_archmage_special2', 'e_endurance', 'max_combat_roll', 'good'),
    ('mc_black_mage_special1', 'e_endurance', 'attrition_mult', 'good'),
    ('mc_admin_special1', 'magic_orb', 'min_combat_roll', 'good'),
    ('magic_inception', 'magic_gain', 'max_combat_roll', 'good'),
    ('antimagic_seal', 'magic_orb', 'max_combat_roll', 'good'),
    ('bloodlust_special', 'magic_orb', 'attrition_mult', 'good'),
    ('witch_special', 'wc_enemy_steal_artifact', 'max_combat_roll', 'good'),
    ('mtriangulation', 'wc_enemy_steal_artifact', 'attrition_mult', 'good'),
    ('wc_free_triang', 'wc_enemy_steal_artifact', 'min_combat_roll', 'good'),
    ('wh_crossbow_cover_shot', 'mr_progress_boost', 'max_combat_roll', 'good'),
    ('magic_master_defence_1', 'magic_gain', 'attrition_mult', 'good'),
    ('magic_master_defence_2', 'magic_epic_cooldown', 'min_combat_roll', 'good'),
    ('mr_curse_expert_spec2', 'mr_progress_boost', 'min_combat_roll', 'good'),
    ('master_nature_spec1', 'master_destruction_spec1', 'min_combat_roll', 'good'),
    ('master_nature_spec2', 'master_destruction_spec1', 'max_combat_roll', 'good'),
    ('psionic_psycho_surgery', 'mr_progress_boost', 'attrition_mult', 'good'),
]
# The same for a fake terrain whose name does not end in _terrain: (the terrain's whole name, kept terrain, slot, tone)
COMPACT_ODD = [
    ('antimagic_seal_terrain2', 'spec_master_alteration', 'min_combat_roll', 'good'),
    ('antimagic_seal_terrain3', 'spec_master_alteration', 'max_combat_roll', 'good'),
    ('antimagic_seal_terrain4', 'spec_master_alteration', 'attrition_mult', 'bad'),
    ('antimagic_seal_terrain5', 'mr_add_option', 'min_combat_roll', 'bad'),
    ('use_ac_inter_mod', 'mr_add_option', 'max_combat_roll', 'good'),
]
DEAD_ODD = ['msscrol_additional_desc']  # used nowhere in script (one commented-out line); its loc key stays
ODD_SFX = '_cancel_negative_supply'
SLOTS = ('min_combat_roll', 'max_combat_roll', 'attrition_mult')
LANGS = ('english', 'french', 'german', 'korean', 'polish', 'russian', 'simp_chinese', 'spanish')
SFX = '_terrain_cancel_negative_supply'
root = os.path.dirname(os.path.abspath(__file__))
TERRAIN_FILE = os.path.join(root, 'common', 'terrain_types', '00_terrains_magicc.txt')
FORMAT_FILE = os.path.join(root, 'common', 'modifier_definition_formats', '01_lifestyle_definitions_magic.txt')
CHANGES = []

def load(p):
    raw = open(p, 'rb').read(); return raw.decode('utf-8-sig'), raw.startswith(b'\xef\xbb\xbf')
def save(p, t, bom):
    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + t.encode('utf-8'))
def split_comment(line):
    inq = False
    for i, c in enumerate(line):
        if c == '"': inq = not inq
        elif c == '#' and not inq: return line[:i], line[i:]
    return line, ''

def drop_block(text, key):
    """Remove a top-level `key = { ... }` block (brace-matched) and the blank line after it."""
    m = re.search(r'(?m)^' + re.escape(key) + r'\s*=\s*\{', text)
    if not m: return text, 0
    i = m.end(); depth = 1
    while depth:
        c = text[i]
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        i += 1
    j = i
    while j < len(text) and text[j] in ' \t': j += 1
    if j < len(text) and text[j] == '\r': j += 1
    if j < len(text) and text[j] == '\n': j += 1
    return text[:m.start()] + text[j:], 1

renames = [(s + SFX, d + SFX) for s, d in MOVES]
# one list for both kinds: (old key, new key, tone, the old terrain's name as written in comments)
CARRIED = [(s + SFX, d + '_terrain_' + k, tone, s) for s, d, k, tone in COMPACT] + \
          [(s + ODD_SFX, d + '_terrain_' + k, tone, s) for s, d, k, tone in COMPACT_ODD]
assert len({c[0] for c in CARRIED}) == len({c[1] for c in CARRIED}) == len(CARRIED)
assert all(k in SLOTS and tone in ('good', 'bad') for _, _, k, tone in COMPACT + COMPACT_ODD)
GONE_TERRAINS = [n + '_terrain' for n in DEAD + [s for s, _ in MOVES] + [c[0] for c in COMPACT]] + \
                [c[0] for c in COMPACT_ODD] + DEAD_ODD
# nothing is written unless both files this script cuts blocks out of are whole
for _p in (TERRAIN_FILE, FORMAT_FILE):
    _t = '\n'.join(split_comment(l)[0] for l in load(_p)[0].split('\n'))
    if _t.count('{') != _t.count('}'):
        raise SystemExit('Braces do not balance in %s: nothing was changed. Fix the file and run again.' % _p)
compact = {old: (new, was) for old, new, _, was in CARRIED}
compact_re = re.compile(r'(?<![A-Za-z0-9_:.])(' + '|'.join(sorted(map(re.escape, compact), key=len, reverse=True))
                        + r')(\s*=\s*)yes(?![A-Za-z0-9_])')
def compact_sub(m):
    return compact[m.group(1)][0] + m.group(2) + '1'
for top in ('common', 'events', 'gui', 'localization'):
    for dp, _, fs in os.walk(os.path.join(root, top)):
        for f in fs:
            p = os.path.join(dp, f); rel = os.path.relpath(p, root)
            if not f.endswith(('.txt', '.gui', '.yml')): continue
            t, bom = load(p); n = 0
            if f.endswith('.yml'):
                for old, new in renames:
                    t, k = re.subn(r'(?m)^(\s*)' + old + r'(:)', r'\g<1>' + new + r'\2', t); n += k
                    t, k = re.subn(r'\$' + old + r'\$', '$' + new + '$', t); n += k
            else:
                lines = t.split('\n')
                for i, line in enumerate(lines):
                    code, com = split_comment(line)
                    for old, new in renames:
                        code, k = re.subn(r'(?<![A-Za-z0-9_])' + old + r'(?![A-Za-z0-9_])', new, code); n += k
                    if ODD_SFX in code and compact_re.search(code):
                        was = ', '.join(compact[m.group(1)][1] for m in compact_re.finditer(code))
                        cr = '\r' if (code + com).endswith('\r') else ''
                        code, k = compact_re.subn(compact_sub, code.rstrip('\r')); n += k
                        com = (com.rstrip('\r') + '; ' if com else ' # ') + 'yes/no line, was ' + was + cr
                    lines[i] = code + com
                t = '\n'.join(lines)
            if n: save(p, t, bom); CHANGES.append((rel, n))

# drop the emptied and dead terrains, and every format block of a terrain that no longer exists
t, bom = load(TERRAIN_FILE); n = 0
for name in GONE_TERRAINS:
    t, k = drop_block(t, name); n += k
if n: save(TERRAIN_FILE, t, bom); CHANGES.append((os.path.relpath(TERRAIN_FILE, root), n))
alive = set(re.findall(r'(?m)^([A-Za-z0-9_]+_terrain)\s*=\s*\{', t))
total = len(re.findall(r'(?m)^[A-Za-z0-9_]+\s*=\s*\{', t))
f, bom = load(FORMAT_FILE); n = 0
for name in [c[0] for c in COMPACT_ODD] + DEAD_ODD:  # their format blocks do not match the pattern below
    for kind in (ODD_SFX, '_advantage'):
        f, k = drop_block(f, name + kind); n += k
for key in re.findall(r'(?m)^([A-Za-z0-9_]+_terrain)_[a-z_]+\s*=\s*\{', f):
    if key not in alive:
        for full in re.findall(r'(?m)^(' + key + r'_[a-z_]+)\s*=\s*\{', f):
            f, k = drop_block(f, full); n += k
if n: save(FORMAT_FILE, f, bom); CHANGES.append((os.path.relpath(FORMAT_FILE, root), n))

# step 3's two generated files: always rebuilt from the table, written only when they differ
def put(rel, text):
    p = os.path.join(root, rel); raw = b'\xef\xbb\xbf' + text.encode('utf-8')
    if not os.path.exists(p) or open(p, 'rb').read() != raw:
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(raw); CHANGES.append((rel, 1))
fmt = ['# Written by apply_ck3_121_terrain_budget.py (step 3). Do not edit by hand: change the table there and run it.',
       '# Each of these number slots carries a yes/no line. The number is hidden and the word Yes follows it.']
for old, new, tone, was in CARRIED:
    fmt.append('%s = { decimals = 0 no_difference_sign = yes prefix = SPN_MOD_HIDE suffix = %s } # %s'
               % (new, 'SPN_MOD_YES_BAD' if tone == 'bad' else 'SPN_MOD_YES', was))
put(os.path.join('common', 'modifier_definition_formats', 'zz_spn_terrain_budget.txt'), '\n'.join(fmt) + '\n')
for lang in LANGS:
    loc = ['l_%s:' % lang,
           ' # Written by apply_ck3_121_terrain_budget.py (step 3). Do not edit by hand. Nothing here is translated text:',
           ' # every line points at the key that holds the words, so a translation of that key shows here too.',
           ' SPN_MOD_HIDE:0 "#spn_mod_hide "', ' SPN_MOD_YES:0 "#!#P $YES$#!"', ' SPN_MOD_YES_BAD:0 "#!#N $YES$#!"']
    loc += [' %s:0 "$%s$"' % (new, old) for old, new, _, _ in CARRIED]
    put(os.path.join('localization', lang, 'zz_spn_terrain_budget_l_%s.yml' % lang), '\n'.join(loc) + '\n')

# guard: no live line may still set a modifier of a terrain that is gone
# (anything but an opening brace after the equals sign: a static modifier may still be NAMED like an old key)
gone_re = re.compile(r'(?<![A-Za-z0-9_:.])(' + '|'.join(sorted(map(re.escape, GONE_TERRAINS), key=len, reverse=True))
                     + r')_[a-z_]+\s*=\s*[^\s{]')
left = []
for top in ('common', 'events', 'gui', 'history'):
    for dp, _, fs in os.walk(os.path.join(root, top)):
        for f in fs:
            if not f.endswith(('.txt', '.gui')): continue
            p = os.path.join(dp, f); t, _b = load(p)
            if '_terrain_' not in t: continue
            for i, line in enumerate(t.split('\n'), 1):
                if gone_re.search(split_comment(line)[0]): left.append('%s:%d' % (os.path.relpath(p, root), i))
if left: print('STILL SET ON A REMOVED TERRAIN (%d):' % len(left)); print('\n'.join(left))
_g = os.path.join(root, 'gui', 'preload', 'zz_spn_textformatting.gui')
if not os.path.exists(_g) or 'name = spn_mod_hide' not in load(_g)[0]:
    print('MISSING: the text format spn_mod_hide (gui/preload/zz_spn_textformatting.gui). Without it every carried '
          'yes/no line shows a "1" before Yes. Put the format block back (see the 2.44 release).')

for rel, n in sorted(CHANGES): print(f'{n:5d}  {rel}')
print(f'\nfake terrains now: {total}' if CHANGES else f'Nothing to change: already applied. Fake terrains: {total}.')
