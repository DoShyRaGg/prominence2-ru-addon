# recipes_pack.py <out.zip>: Paxi datapack with small QoL recipes for this pack.
# - rotten flesh -> leather in a furnace (10 s) or a smoker (5 s); vanilla xp for a cooked item.
# - gunpowder (TACZ eats a lot of it). Black powder is saltpeter + charcoal + sulfur; wood ash (potash) is the
#   old stand-in for saltpeter, blaze powder stands in for sulfur before the player has any. Existing recipes
#   kept: TACZ flint+sugar+charcoal (3), Tech Reborn charcoal dust+sulfur+2 saltpeter (2), BetterEnd sulphur (1).
#   Ours use charcoal items (not Tech Reborn charcoal dust) so they never share inputs with Tech Reborn's recipe.
#   Create mixing versions give one more gunpowder per batch.
import json, sys, zipfile

LEATHER = {
    'leather_from_rotten_flesh_smelting': {'type': 'minecraft:smelting', 'cookingtime': 200},
    'leather_from_rotten_flesh_smoking': {'type': 'minecraft:smoking', 'cookingtime': 100},
}
ASH = [{'item': 'supplementaries:ash'}, {'item': 'techreborn:ashes_dust'}, {'item': 'enchanted:wood_ash'}]
CHARCOAL = [{'item': 'minecraft:charcoal'}]
SULFUR = [{'tag': 'c:sulfur_dusts'}, {'item': 'modern_industrialization:sulfur_dust'}, {'item': 'betterend:crystalline_sulphur'}]
SALTPETER = [{'tag': 'c:saltpeter_dusts'}]
BLAZE = [{'item': 'minecraft:blaze_powder'}]
# name: (ingredients, crafting output, create mixing output)
GUNPOWDER = {
    'ash_sulfur': ([ASH, ASH, CHARCOAL, SULFUR], 3, 4),
    'saltpeter_sulfur': ([SALTPETER, SALTPETER, CHARCOAL, SULFUR], 4, 5),
    'ash_blaze': ([ASH, ASH, CHARCOAL, BLAZE], 2, 3),
}

with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence: QoL recipes'}}))
    for name, r in LEATHER.items():
        r = dict(r, category='misc', ingredient={'item': 'minecraft:rotten_flesh'}, result='minecraft:leather', experience=0.1)
        z.writestr('data/prominence_qol/recipes/%s.json' % name, json.dumps(r, indent=1))
    for name, (ings, n_craft, n_mix) in GUNPOWDER.items():
        z.writestr('data/prominence_qol/recipes/gunpowder/%s.json' % name, json.dumps({
            'type': 'minecraft:crafting_shapeless', 'category': 'misc', 'ingredients': ings,
            'result': {'item': 'minecraft:gunpowder', 'count': n_craft}}, indent=1))
        z.writestr('data/prominence_qol/recipes/gunpowder/mixing_%s.json' % name, json.dumps({
            'type': 'create:mixing', 'ingredients': ings,
            'results': [{'item': 'minecraft:gunpowder', 'count': n_mix}]}, indent=1))
print('recipes', len(LEATHER) + 2 * len(GUNPOWDER))
