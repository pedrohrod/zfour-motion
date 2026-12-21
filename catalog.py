from movements import moves

# id: (pt-BR, en, equipment, group, mode, duration, poster phase)
specs = {
    'squat': ('Agachamento', 'Bodyweight squat', 'none', 'bodyweight', 'rep', 3, 0.5),
    'lunge': ('Afundo', 'Forward lunge', 'none', 'bodyweight', 'rep', 4, 0.5),
    'split_squat': ('Agachamento dividido', 'Split squat', 'none', 'bodyweight', 'rep', 3, 0.5),
    'step_up': ('Subida no banco', 'Step-up', 'bench', 'bodyweight', 'rep', 4, 0.245),
    'glute_bridge': ('Ponte de glúteo', 'Glute bridge', 'none', 'bodyweight', 'rep', 3, 0.5),
    'single_leg_bridge': ('Ponte unilateral', 'Single-leg bridge', 'none', 'bodyweight', 'rep', 3, 0.5),
    'calf_raise': ('Elevação de panturrilha', 'Calf raise', 'none', 'bodyweight', 'rep', 3, 0.5),
    'push_up': ('Flexão', 'Push-up', 'none', 'bodyweight', 'rep', 3, 0.26),
    'incline_push_up': ('Flexão inclinada', 'Incline push-up', 'bench', 'bodyweight', 'rep', 3, 0.21),
    'plank': ('Prancha', 'Plank', 'none', 'bodyweight', 'hold', 3, 0),
    'side_plank': ('Prancha lateral', 'Side plank', 'none', 'bodyweight', 'hold', 3, 0),
    'hollow_hold': ('Prancha invertida curta (hollow)', 'Hollow hold', 'none', 'bodyweight', 'hold', 3, 0),
    'bird_dog': ('Bird-dog', 'Bird dog', 'none', 'bodyweight', 'alternating', 6, 0.25),
    'dead_bug': ('Dead bug', 'Dead bug', 'none', 'bodyweight', 'alternating', 6, 0.25),
    'bent_over_row': ('Remada curvada', 'Bent-over row', 'dumbbells', 'weighted', 'rep', 3, 0.39),
    'romanian_deadlift': ('Levantamento terra romeno', 'Romanian deadlift', 'dumbbells', 'weighted', 'rep', 4, 0.44),
    'shoulder_press': ('Desenvolvimento de ombros', 'Shoulder press', 'dumbbells', 'weighted', 'rep', 3, 0.32),
    'ski_erg': ('SkiErg', 'SkiErg', 'ski_erg', 'hyrox', 'rep', 3, 0.16),
    'sled_push': ('Empurrar o trenó', 'Sled push', 'sled', 'hyrox', 'alternating', 2, 0.01),
    'sled_pull': ('Puxar o trenó', 'Sled pull', 'sled_rope', 'hyrox', 'alternating', 3, 0.025),
    'burpee_broad_jump': ('Burpee com salto à frente', 'Burpee broad jump', 'none', 'hyrox', 'rep', 6, 0.377),
    'rowing': ('Remo', 'Rowing', 'rower', 'hyrox', 'rep', 3, 0.26),
    'farmers_carry': ('Caminhada do fazendeiro', 'Farmer’s carry', 'kettlebells', 'hyrox', 'alternating', 2, 0.01),
    'sandbag_lunge': ('Afundo com saco de areia', 'Sandbag lunge', 'sandbag', 'hyrox', 'alternating', 6, 0.25),
    'wall_ball': ('Wall balls', 'Wall balls', 'wall_ball_target', 'hyrox', 'rep', 4, 0.574),
    'run_km': ('Corrida de 1 km', '1 km run', 'none', 'hyrox', 'alternating', 1.5, 0.32),
}
assert set(moves)==set(specs), "Each movement needs one catalog entry"
catalog={}
for key,(pt,en,gear,group,mode,seconds,poster) in specs.items():
    catalog[key]=dict(id=key,name={'pt-BR':pt,'en':en},equipment=gear,
        group=group,mode=mode,duration=seconds,video=f'videos/{key}.mp4',
        poster=f'posters/{key}.jpg',posterPhase=poster)
