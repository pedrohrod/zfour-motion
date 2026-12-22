# Review status

All clips are prototypes: the poses are written in code and drawn with a 3D athlete by the renderer in this repository. A qualified coach should confirm each movement before it is used as instruction. To report a wrong pose, open an issue in this repository with the exercise id (for example `wger_184`) and what is wrong.

| ID | Name | Status | Notes |
| --- | --- | --- | --- |
| `squat` | Bodyweight squat | prototype |  |
| `lunge` | Forward lunge | prototype |  |
| `split_squat` | Split squat | prototype |  |
| `step_up` | Step-up | prototype |  |
| `glute_bridge` | Glute bridge | prototype | Fixed. Shoulder, hip and knee joints are collinear at the top (were already almost collinear; the torso angle was raised by about 1 degree and the feet by 9 mm). The pelvis mesh may still read slightly low. |
| `single_leg_bridge` | Single-leg bridge | prototype | Fixed. Same change as glute_bridge; the raised leg continues the line. |
| `calf_raise` | Calf raise | prototype |  |
| `push_up` | Push-up | prototype |  |
| `incline_push_up` | Incline push-up | prototype |  |
| `plank` | Plank | prototype |  |
| `side_plank` | Side plank | prototype |  |
| `hollow_hold` | Hollow hold | prototype |  |
| `bird_dog` | Bird dog | prototype |  |
| `dead_bug` | Dead bug | prototype |  |
| `bent_over_row` | Bent-over row | prototype | Partly fixed. Head now follows a neutral line instead of hanging with the torso. The torso is a fixed lofted shape in the rig, so its upper-back curve cannot be flattened further. |
| `romanian_deadlift` | Romanian deadlift | prototype | Partly fixed. Same head change; the torso mesh curve remains. |
| `shoulder_press` | Shoulder press | prototype |  |
| `ski_erg` | SkiErg | prototype |  |
| `sled_push` | Sled push | prototype |  |
| `sled_pull` | Sled pull | prototype |  |
| `burpee_broad_jump` | Burpee broad jump | prototype |  |
| `rowing` | Rowing | prototype |  |
| `farmers_carry` | Farmer’s carry | prototype |  |
| `sandbag_lunge` | Sandbag lunge | prototype |  |
| `wall_ball` | Wall balls | prototype |  |
| `run_km` | 1 km run | prototype |  |
| `wger_184` | Deadlift | prototype | Fixed. Now a hip hinge: hips above the knees and below the shoulders at the bottom, flat back, bar against the shins over mid-foot, plates on the floor, upright at the top with the bar at the hips. The back is a straight rod, so flatness is by construction; check the lumbar and head position. |
| `wger_1088` | Dumbbell sumo deadlift | prototype |  |
| `wger_1612` | Kettlebell sumo deadlift | prototype |  |
| `wger_1392` | Good morning | prototype |  |
| `wger_294` | Barbell hip thrust | prototype |  |
| `wger_1642` | Dumbbell hip thrust | prototype |  |
| `wger_1613` | Banded glute kickback | prototype |  |
| `wger_1616` | Dumbbell donkey kick | prototype |  |
| `wger_1141` | Single-leg arabesque | prototype |  |
| `wger_1387` | Straight-leg front kicks | prototype |  |
| `wger_1620` | Seated dumbbell calf raise | prototype |  |
| `wger_1325` | Skater bound | prototype |  |
| `wger_1804` | Ankle dorsiflexion rock | prototype |  |
| `wger_1864` | Ankle circles | prototype |  |
| `wger_1865` | Banded ankle mobilization | prototype |  |
| `wger_1274` | Seated calf stretch | prototype |  |
| `wger_1239` | Standing calf stretch | prototype |  |
| `wger_1275` | Banded plantar flexion | prototype |  |
| `wger_1854` | Calf foam roll | prototype |  |
| `wger_1856` | Anterior shin foam roll | prototype |  |
| `wger_957` | Bird dog | prototype |  |
| `wger_1091` | Shoulder tap plank | prototype |  |
| `wger_1105` | Seated knee tuck | prototype |  |
| `wger_1193` | Dumbbell Russian twist | prototype |  |
| `wger_1650` | Dumbbell side bend | prototype |  |
| `wger_167` | Crunch | prototype |  |
| `wger_377` | Lying leg raise | prototype |  |
| `wger_1479` | Elbow strike crunch | prototype |  |
| `wger_1573` | Ab wheel rollout | prototype |  |
| `wger_1377` | Trunk rotation | prototype |  |
| `wger_576` | Side crunch | prototype |  |
| `wger_1648` | Weighted crunch | prototype |  |
| `wger_1348` | Back extension | prototype |  |
| `wger_301` | Hyperextension | prototype |  |
| `wger_81` | One-arm dumbbell row | prototype |  |
| `wger_1283` | Incline bench dumbbell row | prototype |  |
| `wger_2773` | Single-arm backpack row | prototype |  |
| `wger_566` | Barbell shoulder press | prototype |  |
| `wger_1893` | Barbell overhead press | prototype |  |
| `wger_1084` | Dumbbell floor press | prototype |  |
| `wger_73` | Barbell bench press | prototype | Fixed. Bar lowers to the middle of the chest and locks out over the shoulders; feet flat on the floor. |
| `wger_1732` | Band face pull | prototype |  |
| `wger_1639` | Bent-over dumbbell face pull | prototype | Partly fixed. Same head change as bent_over_row; the visible upper-back curve of the torso mesh remains. |
| `wger_960` | Kettlebell swing | prototype | Fixed. Bottom is now a hinge (hips back, shins near vertical, flat back, bell behind between the thighs); top is upright with the arms at chest height. The kettlebell passes close to the thighs. |
| `wger_1556` | Devil press | prototype |  |
| `wger_1861` | Side stretch | prototype |  |
| `wger_1862` | Hip circles | prototype |  |
| `wger_1863` | Supine hip rotation | prototype |  |
| `wger_1867` | Hip flexor stretch | prototype |  |
| `wger_1868` | Twisting lunge | prototype |  |
| `wger_1869` | Supine figure four | prototype |  |
| `wger_1870` | Supine hamstring strap stretch | prototype |  |
| `wger_1872` | Pigeon stretch | prototype |  |
| `wger_1874` | Runner's lunge | prototype |  |
| `wger_1875` | Standing IT band stretch | prototype |  |
| `wger_1452` | Knee to chest | prototype |  |
| `wger_2687` | Quadriceps stretch | prototype |  |
| `wger_1855` | Hamstring foam roll | prototype |  |
| `wger_1857` | IT band foam roll | prototype |  |
| `wger_1858` | Quadriceps foam roll | prototype |  |
| `wger_1859` | Glute foam roll | prototype |  |
| `wger_1801` | Barbell back squat | prototype | New. Bar on the upper back, hip crease just below knee top, torso lean about 40 degrees. Hand width is fixed; elbow position approximate. |
| `wger_257` | Barbell front squat | prototype | New. Bar in front-rack on the shoulders, elbows forward, torso more upright. The rig has no wrist model, so the hand grip on the bar is approximate and the hands sit close to the neck. |
| `wger_203` | Dumbbell goblet squat | prototype | New. One dumbbell vertical at the chest, cupped by both hands; thighs reach parallel. |
| `wger_1640` | Dumbbell front squat | prototype | New. One dumbbell on each shoulder, elbows forward. Dumbbell orientation (handle pointing forward) is a choice, not from a reference. |
| `wger_1653` | Dumbbell lateral squat | prototype | New. Front view. Hips shift side to side over a very wide stance (about 1.2 m between feet) so the straight leg can stay flat; the stance is wider than many coaches would use. Torso stays vertical. |
| `wger_1733` | Isometric squat hold | prototype | New. Static hold, thighs parallel, arms straight forward at shoulder height. |
| `wger_2620` | Hip-dominant squat | prototype | New. The source lists this as "Reverse V-squat"; the reference is uncertain, so this is a generic hip-dominant squat (hips back, shins near vertical, torso about 45 degrees, arms forward). Needs confirmation of what the name means. |
| `wger_206` | Dumbbell walking lunge | prototype | New. Fixed-stage lunge (feet slide, hip drops) like sandbag_lunge, so it does not travel forward like a real walking lunge. |
| `wger_1651` | Dumbbell reverse lunge | prototype | New. Rear foot steps back, front foot stays planted at the origin and the hip moves back; both knees near 90 degrees. |
| `wger_1830` | Barbell reverse lunge | prototype | New. Same as the dumbbell reverse lunge with the barbell on the upper back. |
| `wger_1604` | Sliding lateral lunge | prototype | New. Front view (slightly turned). Same side for the whole loop. The slide is modelled as a straight leg with the foot on the floor; there is no slider or towel drawn. |
| `wger_1734` | Kettlebell lunge | prototype | New. Kettlebell goblet-held at the chest, forward lunge on the fixed stage; the kettlebell hangs world-vertical and the hand grip is approximate. |
| `wger_456` | Pistol squat | prototype | New. Free leg straight and slightly raised, arms forward. The standing heel stays down; the depth is limited so the hip clears the floor, so it is not a full ass-to-grass pistol. |
| `wger_1736` | Single-leg dumbbell deadlift | prototype | New. Standing leg keeps a slight bend, free leg in line with the torso; the dumbbell passes in front of the standing shin. Only the opposite hand holds it. |
| `wger_1641` | Single-leg kettlebell deadlift | prototype | New. Same as the dumbbell version with a kettlebell. |
| `wger_2619` | Single-leg soft landing hold | prototype | New. Small hop, landing on one leg in a quarter squat, hold, reset. The hop is short and the take-off has no counter-movement. |
| `wger_2618` | Lateral band walk | prototype | New. Front view. Hips stay at quarter-squat height; two steps one way and two back. Band is a straight line between the shins. |
| `wger_2494` | Band terminal knee extension | prototype | New. Side view. Both knees extend together (the rig keeps both feet planted and moves the hip), so the planted leg is not perfectly still. Band drawn from the post to behind the working knee. |
