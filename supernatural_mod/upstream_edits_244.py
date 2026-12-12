"""
Supernatural 2.44 -- the release's edits to Witchcraft-origin files (WORK-ORDER-2.44-final).
Loaded by apply_upstream_edits.py (register(E)) after the 2.42 entries; same (file, old, new) rules: idempotent, anchor-checked.
Generated from the build's record of every such edit (each was made through the same helper that recorded it).
Three 2.44 changes live in apply_upstream_edits.py itself, because older entries there carry the lines they change:
the capstone guard (CAP38E, Magic Paths rule), the 2.34 True Witch entry and the 2.39 B2 Mage entry (the one-path
warnings), and the two 2.39 B14 health entries, which are retired (_RETIRED_244).
"""

def register(E):
    # 2.44: remove the duplicate catch-all alert (Supernatural's 10_spn_lifestyle.txt owns it)
    E('common/important_actions/01_lifestyle_magic.txt',
      '### CHOOSE LIFESTYLE\naction_can_spend_perk_point = {\n\ttype = alert\n\tcheck_create_action = {\n\t\tif = {\n\t\t\tlimit = { # Future-proofing\n\t\t\t\thas_any_focus = yes\n\t\t\t\tNOR = {\n\t\t\t\t\thas_focus_intrigue = yes\n\t\t\t\t\thas_focus_diplomacy = yes\n\t\t\t\t\thas_focus_learning = yes\n\t\t\t\t\thas_focus_martial = yes\n\t\t\t\t\thas_focus_stewardship = yes\n\t\t\t\t\thas_focus_wanderer = yes\n\t\t\t\t\thas_focus = witch_focus\n\t\t\t\t\thas_focus = arcane_focus\n\t\t\t\t\thas_focus = manipulation_focus\n\t\t\t\t\thas_focus = destruction_focus\n\t\t\t\t}\n\t\t\t\tperk_points > 0\n\t\t\t\tis_adult = yes\n\t\t\t}\n\t\t\ttry_create_important_action = {\n\t\t\t\timportant_action_type = action_can_spend_perk_point\n\t\t\t\tactor = root\n\t\t\t}\n\t\t}\n\t}\n\n\teffect = {\n\t\tscope:actor = {\n\t\t\topen_view_data = {\n\t\t\t\tview = lifestyle\n\t\t\t}\n\t\t}\n\t}\n}\n\n',
      "### CHOOSE LIFESTYLE\n# Supernatural 2.44 (WORK-ORDER-2.44 E 3 row 1): action_can_spend_perk_point was defined here and again in Supernatural's\n# 10_spn_lifestyle.txt, which loads later and replaces it (database_conflicts.log). The catch-all lives there only now.\n\n")
    # 2.44: the magic alert reads has_spendable_perk_point_trigger, as vanilla's alerts do since 1.21.1
    E('common/important_actions/01_lifestyle_magic.txt',
      '\t\t\t\t\thas_focus = arcane_focus\n\t\t\t\t}\n\t\t\t\tperk_points > 0\n\t\t\t\tis_adult = yes',
      '\t\t\t\t\thas_focus = arcane_focus\n\t\t\t\t}\n\t\t\t\thas_spendable_perk_point_trigger = yes # 2.44 (Supernatural, 1.21.1 port R2): was perk_points > 0, as vanilla 1.21.1\n\t\t\t\tis_adult = yes')
    # 2.44: the demonic alert reads has_spendable_perk_point_trigger, as vanilla's alerts do since 1.21.1
    E('common/important_actions/01_lifestyle_magic.txt',
      '\t\t\t\t\thas_focus = destruction_focus\n\t\t\t\t}\n\t\t\t\tperk_points > 0\n\t\t\t\tis_adult = yes',
      '\t\t\t\t\thas_focus = destruction_focus\n\t\t\t\t}\n\t\t\t\thas_spendable_perk_point_trigger = yes # 2.44 (Supernatural, 1.21.1 port R2): was perk_points > 0, as vanilla 1.21.1\n\t\t\t\tis_adult = yes')
    # 2.44 C1: remove Witchcraft's two health overrides that vanilla always replaced; immune_to_epidemic moves to zz_spn_244_health_triggers.txt
    E('common/scripted_triggers/20_health_overwritten_triggers.txt',
      "# Will this character suffer age-related health issues, factoring how healthy they actually are vs. what their age is?\nage_ranked_health_vulnerability_threshold_trigger = {\n\tOR = {\n\t\t# If you're already having problems...\n\t\thas_trait = infirm\n\t\t# Otherwise, we check health crossed against age.\n\t\t## Characters that are this old are vulnerable regardless of health.\n\t\tage >= 90\n\t\t## Else, the higher your health is, the older you need to be to suffer age-related health problems.\n\t\tAND = {\n\t\t\tage >= 70\n\t\t\thealth <= good_health\n\t\t\tage >= 80\n\t\t}\n\t\tAND = {\n\t\t\thealth <= medium_health\n\t\t\tage >= 70\n\t\t}\n\t\tAND = {\n\t\t\thealth <= fine_health\n\t\t\tage >= 60\n\t\t}\n\t\tAND = {\n\t\t\thealth <= poor_health\n\t\t\tage >= 50\n\t\t}\n\t\tAND = {\n\t\t\thealth <= dying_health\n\t\t\tage >= 40\n\t\t}\n\t}\n\tNOT = { has_trait = immortal }\n    NOT = { has_trait_with_flag = is_immortal }\n\tNOR = {\n\t\tAND = {\n\t\t\thas_trait = archmage\n\t\t\thas_trait_xp = {\n\t\t\t\ttrait = archmage\n\t\t\t\ttrack = secret_knowledge\n\t\t\t\tvalue > 99\n\t\t\t}\n\t\t}\n\t\tis_a_demon_trigger = yes\n\t\thas_trait = yaga\n\t\tis_the_choosen_one_trigger = yes\n\t\tany_character_artifact = {\n\t\t\thas_variable = magic_ring\n\t\t}\n\t\thas_trait = immortal1\n\t\thas_trait = immortal2\n\t\thas_trait = necromancer\n\t\thas_character_flag = me_death_project_done\n\t\tis_immortal = no\n\t}\n}\n#Has this character already developed immunity to the epidemic?\nimmune_to_epidemic = {\n\tNOR = {\n\t\tis_target_in_variable_list = {\n\t\t\tname = immunised_plagues\n\t\t\ttarget = $EPIDEMIC$\n\t\t}\n\t\thas_trait = immortal1\n\t\thas_trait = necromancer\n\t\thas_trait = yaga\n\t\tis_the_choosen_one_trigger = yes\n\t\tis_a_demon_trigger = yes\n\t\thas_trait = golem\n\t}\n}\n",
      '# Supernatural 2.44 (WORK-ORDER-2.44 C1, EVIDENCE-2.44 2.2) -- Witchcraft\'s copies of age_ranked_health_vulnerability_threshold_trigger\n# and immune_to_epidemic stood here. This file sorts before vanilla\'s 20_health_triggers.txt ("o" before "t"), so vanilla\'s\n# loaded last and replaced both (database_conflicts.log, 1 Dec): neither ever ran. The age trigger as written was also\n# false for every mortal (its closing NOR held is_immortal = no). Removed. immune_to_epidemic lives in Supernatural\'s\n# zz_spn_244_health_triggers.txt now, which loads after vanilla\'s; the age trigger is vanilla\'s, as it always was in play.\n')
    # 2.44 C4: Witchcraft's first mminion/mmaster pair; the _overwritten file's pair is in force
    E('common/scripted_relations/01_magic_scripted_relations.txt',
      'mminion = {\n\tcorresponding = mmaster\n\ttitle_grant_target = yes\n\topposites = {\n\t\trival\n\t\tnemesis\n\t\tbully\n\t\tvictim\n\t\tpotential_rival\n\t\tmmaster\n\t}\n\topinion = 150\n}\n\nmmaster = {\n\tcorresponding = mminion\n\topposites = {\n\t\trival\n\t\tnemesis\n\t\tbully\n\t\tvictim\n\t\tpotential_rival\n\t\tmminion\n\t}\n\topinion = 400\n\ttitle_grant_target = yes\n}',
      '# Supernatural 2.44 (EVIDENCE-2.44 3 row 3): mminion and mmaster were defined here and again in\n# 01_magic_scripted_relations_overwritten.txt, which loads later and is the one in force (database_conflicts.log).\n')
    # 2.44 F3: the one-path warning only under the one-path rule
    E('common/lifestyle_perks/00_magic_2_blackmagic_tree_perks.txt',
      '\t\tcustom_tooltip = warlock_perk_tt\n',
      '\t\tif = { limit = { spn_magic_paths_open_trigger = no } custom_tooltip = warlock_perk_tt } # 2.44: the Magic Paths rule; the warning is true only when one path is the rule\n')
    # 2.44 round 4: the yearly artifact placement is fired by spn_244_artifact_pace (from year 5, three years in ten), not every year from the first
    E('common/on_action/yearly2_on_actions.txt',
      '\t\tmagic_ev.99\t\t#artifacts\n',
      '\t\t#magic_ev.99\t\t#artifacts -- 2.44 (Supernatural): paced by spn_244_artifact_pace (zz_spn_244_on_actions.txt)\n')
    # 2.44 round 4: Merlin never takes Become a Conqueror (vanilla flag had_laamp_conq_decision)
    E('common/scripted_effects/00_variety_magic_effects.txt',
      '\t\t\t\tadd_character_flag = merlin_dude\n',
      "\t\t\t\tadd_character_flag = merlin_dude\n\t\t\t\tadd_character_flag = had_laamp_conq_decision # 2.44 (Supernatural): vanilla's own flag; Become a Conqueror is never offered to him\n")
    # 2.44 round 4: mage_war_on_action does not draft for a legend (attacker, trigger)
    E('common/on_action/yearly2_on_actions.txt',
      '\n\t\t\tscope:attacker = {\n\t\t\t\thas_trait = archmage\n\t\t\t\tis_ai = yes\n',
      '\n\t\t\tscope:attacker = {\n\t\t\t\thas_trait = archmage\n\t\t\t\tis_ai = yes\n\t\t\t\tNOT = { has_character_flag = special_magic_character } # 2.44 (Supernatural): the legends raise no minion armies\n')
    # 2.44 round 4: mage_war_on_action does not draft for a legend (attacker, effect)
    E('common/on_action/yearly2_on_actions.txt',
      '\n\t\t\t\tscope:attacker = {\n\t\t\t\t\thas_trait = archmage\n\t\t\t\t\tis_ai = yes\n',
      '\n\t\t\t\tscope:attacker = {\n\t\t\t\t\thas_trait = archmage\n\t\t\t\t\tis_ai = yes\n\t\t\t\t\tNOT = { has_character_flag = special_magic_character } # 2.44 (Supernatural): the legends raise no minion armies\n')
    # 2.44 round 4: mage_war_on_action does not draft for a legend (defender, trigger)
    E('common/on_action/yearly2_on_actions.txt',
      '\n\t\t\tscope:defender = {\n\t\t\t\thas_trait = archmage\n\t\t\t\tis_ai = yes\n',
      '\n\t\t\tscope:defender = {\n\t\t\t\thas_trait = archmage\n\t\t\t\tis_ai = yes\n\t\t\t\tNOT = { has_character_flag = special_magic_character } # 2.44 (Supernatural): the legends raise no minion armies\n')
    # 2.44 round 4: mage_war_on_action does not draft for a legend (defender, effect)
    E('common/on_action/yearly2_on_actions.txt',
      '\n\t\t\t\tscope:defender = {\n\t\t\t\t\thas_trait = archmage\n\t\t\t\t\tis_ai = yes\n',
      '\n\t\t\t\tscope:defender = {\n\t\t\t\t\thas_trait = archmage\n\t\t\t\t\tis_ai = yes\n\t\t\t\t\tNOT = { has_character_flag = special_magic_character } # 2.44 (Supernatural): the legends raise no minion armies\n')
