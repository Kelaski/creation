# Small map assets: inventory and order (2026-12-18)

keter, 2026-12-18: redo every small-map asset, each one separately so all are equally high quality.
79 models: 57 street, 15 furniture, 6 buildings with their signs, the door set. State is judged from one
front picture each plus a few views of the map and rooms; every asset gets a full close look when its turn
comes. Triangles are the visible model's, read from the .glb files. Copies are the ones placed in the
map's scene; "built" means a script places them. The tables show the state before the redo.

**Progress:** groups 1 to 6 (cars, street furniture, yards, plants, road damage, border and landmarks)
and all furniture are rebuilt, then the gas station, diner, laundromat, cinema (with their signs) and the
door set. The motel and the fire station, with their signs, are still to do.

Every asset goes through its own steps: references, 3 sketches, build, close-up pictures from all sides,
its own quality check (gaps, floating parts, clipping, hollow parts, smooth curves, wear), then the map checks.

## 1. Cars and wrecks
| Model | Copies | Triangles | State now |
|---|---|---|---|
| car_a (sedan) | 2 | 5,332 | Boxy, clean flat paint, no wear; same nose as the other cars |
| car_b (wagon) | 3 | 5,520 | Same body as the sedan, clean; plain box on the roof |
| car_c (pickup) | 3 | 5,304 | Same nose and cab, clean |
| car_wreck (also the version without lights) | 5 | 6,016 | Best of the cars, but rust is square patches; five alike |
| scrap_pile | 2 | 11,098 | Stacked cars are flat slabs, older than the street cars |
| bus_wreck | 1 | 88,271 | Detailed and recent; paint still quite clean |
| tanker_wreck | 1 | 12,768 | Good shape; flat clean paint, plain wheels |

## 2. Street furniture
| Model | Copies | Triangles | State now |
|---|---|---|---|
| street_lamp | built | not counted | Thin plain pole |
| bench | 5 | 1,592 | Simple; little wear |
| bus_stop | 1 | 1,356 | Very simple; flat posters, clean glass |
| hydrant | 6 | 2,456 | Good; needs wear |
| trash_can | 4 | 1,822 | Good shape; flat paint |
| news_box | 3 | 3,470 | Good shape; flat paint |
| yield_sign | 4 | 962 | Plain |
| square_island | 1 | 7,906 | Good; clean stone, visible flat segments on the curb |
| selfie_statue | 1 | 62,437 | Figure already tuned with keter; only the plinth is a candidate |
| utility_pole | 8 | 2,600 | Good shape; smooth plain wood |
| billboard | 1 | 2,570 | Clean board, flat paper squares |
| billboard_roof | 2 | 12,260 | Good frame; clean board |
| welcome_sign | 1 | 2,008 | Clean board, few parts |

## 3. Yards and alleys
| Model | Copies | Triangles | State now |
|---|---|---|---|
| dumpster | 6 | 4,850 | Hollow, good; rust is square patches, round flat stain |
| barrel_group | 4 | 1,909 | Plain drums, hard-edged rust bands |
| crate_pile | 3 | 9,344 | Good shape; one wood color |
| pallet_stack | 4 | 5,680 | Good shape; one wood color |
| cardboard_pile | 2 | 1,004 | Plain boxes |
| trash_bags | 2 | 1,784 | Plain balls with knots |
| clothesline | 3 | 1,743 | Flat cloth cutouts |
| garden_plot | 3 | 7,400 | Plants are stacked blobs |
| wall_lean_to | 4 | 4,927 | Good; roof sheets clean |
| camp_tent | 1 | 3,328 | Flat stiff canvas |
| pool_dry | 1 | 18,268 | Good; rails very clean |

## 4. Plants and nature
| Model | Copies | Triangles | State now |
|---|---|---|---|
| tree | 9 | 6,028 | Faceted blob leaves, one shape nine times; weakest for how often it is seen |
| bush | 5 | 2,110 | Faceted ball |
| shrub | 3 | 1,850 | Faceted blobs |
| grass_patch | 9 | 1,584 | Thick stiff blades |
| wildflowers | 5 | 1,870 | Sparse, flat leaf discs |
| leaf_litter | 6 | 491 | Flat brown shapes |
| rock | 3 | 1,300 | Balls with moss slabs standing off the surface |
| stump | 4 | 845 | Roots are straight wedges |
| log_fallen | 2 | 1,161 | Plain cylinders |
| fallen_tree | 1 | 6,018 | Root plate is a disc with spikes, blob leaves |
| tree_pit | 4 | 1,361 | Flat grate, blob leaves |
| planter_box | 3 | 2,180 | Clean box, blob plants |

## 5. Road and sidewalk damage
| Model | Copies | Triangles | State now |
|---|---|---|---|
| road_blowout | 2 | 3,163 | Dirt is a flat many-sided shape |
| road_blowout_small | 4 | 2,164 | Same |
| road_cracks | 4 | 1,474 | Thin lines only |
| tar_patch | 4 | 1,180 | Hard-edged flat shapes |
| walk_break | 5 | 2,464 | Good idea; clean slabs |
| manhole | 4 | 610 | Simple |
| storm_drain | 4 | 515 | Simple |
| puddle | 5 | 203 | Flat many-sided shape |

## 6. Border and landmarks
| Model | Copies | Triangles | State now |
|---|---|---|---|
| fence_panel | built | not counted | Flat brick with small flat posters and square leaves |
| fence_post | built | not counted | Plain brick column |
| gate | built | not counted | Flat sheet with a repeating chip pattern |
| water_tower | 1 | 3,818 | Good outline; clean |
| grain_silo | 1 | 4,574 | Good outline; clean, windows are flat squares |
| fallen_overpass | 1 | 7,764 | Good outline; thin detail |

## 7. Buildings, each with its own furniture
| Model | Triangles | State now |
|---|---|---|
| gas_station | 21,726 | Good outline; large bare walls at the back |
| diner | 20,144 | Plain box with a good sign; bare back |
| laundromat | 36,642 | Good inside; plain lower walls |
| cinema | 24,894 | Strong front; back and sides nearly bare |
| motel | 39,530 | Good shape; repeated windows, plain back |
| fire_station | 50,294 | Strongest building; large bare rooms |

Rooms in all of them share the same stained wall look, so each gets its own finish.

| Furniture | Small-map buildings that use it | State now |
|---|---|---|
| bed | fire station, motel, laundromat | Same quilt bed in all three |
| sofa | fire station, motel, laundromat | Same sofa in all three; boxy cushions |
| wardrobe | fire station, motel, laundromat | Same clean wardrobe in all three |
| fridge | fire station, diner, laundromat | Dot-like chips; same one in all three |
| kitchen_counter | fire station, diner, laundromat | Paint loss in straight stripes |
| shelf_looted | fire station, motel, gas station | Good; repeated rust blots |
| bookcase | fire station, laundromat | Clean and full, not abandoned |
| teacher_desk | fire station, motel | A school desk; clean |
| counter | motel, gas station | Clean wood |
| vending_machine | motel, gas station | Clean, glare hides the snacks |
| mall_bench | laundromat, cinema | Clean, with a shopping bag |
| lockers | fire station | Good; repeated rust blots |
| food_table | fire station | Clean; one seat missing |
| popcorn_counter | cinema | Good; clean |
| theater_seats | cinema | Good; needs torn cloth |
| door set | every building | One leaf design in three paints |

## Shared with the medium and large maps
Street models also placed there: bench, billboard, bus_stop, bush, car_a, car_b, car_c, hydrant,
news_box, rock, shrub, trash_can, tree, welcome_sign. All 15 furniture models are also used by buildings
that are not on the small map. Those keep their outer size and collision if the new models are shared.
