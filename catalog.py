from movements import moves

# id: (English name, equipment, group, mode, duration, poster phase)
specs = {
    'squat': ('Bodyweight squat', 'none', 'bodyweight', 'rep', 3, 0.5),
    'lunge': ('Forward lunge', 'none', 'bodyweight', 'rep', 4, 0.5),
    'split_squat': ('Split squat', 'none', 'bodyweight', 'rep', 3, 0.5),
    'step_up': ('Step-up', 'bench', 'bodyweight', 'rep', 4, 0.245),
    'glute_bridge': ('Glute bridge', 'none', 'bodyweight', 'rep', 3, 0.5),
    'single_leg_bridge': ('Single-leg bridge', 'none', 'bodyweight', 'rep', 3, 0.5),
    'calf_raise': ('Calf raise', 'none', 'bodyweight', 'rep', 3, 0.5),
    'push_up': ('Push-up', 'none', 'bodyweight', 'rep', 3, 0.26),
    'incline_push_up': ('Incline push-up', 'bench', 'bodyweight', 'rep', 3, 0.21),
    'plank': ('Plank', 'none', 'bodyweight', 'hold', 3, 0),
    'side_plank': ('Side plank', 'none', 'bodyweight', 'hold', 3, 0),
    'hollow_hold': ('Hollow hold', 'none', 'bodyweight', 'hold', 3, 0),
    'bird_dog': ('Bird dog', 'none', 'bodyweight', 'alternating', 6, 0.25),
    'dead_bug': ('Dead bug', 'none', 'bodyweight', 'alternating', 6, 0.25),
    'bent_over_row': ('Bent-over row', 'dumbbells', 'weighted', 'rep', 3, 0.39),
    'romanian_deadlift': ('Romanian deadlift', 'dumbbells', 'weighted', 'rep', 4, 0.44),
    'shoulder_press': ('Shoulder press', 'dumbbells', 'weighted', 'rep', 3, 0.32),
    'ski_erg': ('SkiErg', 'ski_erg', 'hyrox', 'rep', 3, 0.16),
    'sled_push': ('Sled push', 'sled', 'hyrox', 'alternating', 2, 0.01),
    'sled_pull': ('Sled pull', 'sled_rope', 'hyrox', 'alternating', 3, 0.025),
    'burpee_broad_jump': ('Burpee broad jump', 'none', 'hyrox', 'rep', 6, 0.377),
    'rowing': ('Rowing', 'rower', 'hyrox', 'rep', 3, 0.26),
    'farmers_carry': ('Farmer’s carry', 'kettlebells', 'hyrox', 'alternating', 2, 0.01),
    'sandbag_lunge': ('Sandbag lunge', 'sandbag', 'hyrox', 'alternating', 6, 0.25),
    'wall_ball': ('Wall balls', 'wall_ball_target', 'hyrox', 'rep', 4, 0.574),
    'run_km': ('1 km run', 'none', 'hyrox', 'alternating', 1.5, 0.32),
}
from extra import register
register(moves,specs)
assert set(moves)==set(specs), "Each movement needs one catalog entry"
catalog={}
for key,(en,gear,group,mode,seconds,poster) in specs.items():
    catalog[key]=dict(id=key,name={'en':en},equipment=gear,
        group=group,mode=mode,duration=seconds,video=f'videos/{key}.mp4',
        poster=f'posters/{key}.jpg',posterPhase=poster)
catalog["wger_957"]["equivalentTo"]="bird_dog"
