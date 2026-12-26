from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time
import sys


width, height = 1000, 800            
camY = 70                             

cam_mode = 'third'                  
cam_angle_deg = 27                  
cam_height = 400                
cam_radius = 900                   
cam_angle_step = 3.5                  
cam_height_step = 18               
cam_height_min = 120
cam_height_max=800 


lane_width = 300
list_lane = (-lane_width, 0.0, lane_width)  
car_Y = -800                                
car_Z = 18                             
lane_index = 1                               
car_x = list_lane[lane_index]                


stripe_l = 120
stripe_gap = 80
stripe_h = 8


road_scroll = 0             
base_speed = 0.5                
max_speed = 3            
scroll_speed = base_speed        
speed_ramp = 0.001                
last_frame_time = None            
rng = random.Random(1337)         


obstacles = []
spawn_timer = 0
spawn_interval = (0.6, 1.2)      

score_start_time = None
current_score = 0             
best_score = 0
paused = False
game_over = False


coins_collected = 0
coin_value = 10                  
total_score = 0                  

rain_enabled = True
rain_drops = []
num_drops = 450
rain_speed = 300
rain_area_x = 650
rain_area_y = 1700
rain_area_z = 650

road_scroll = 0
switch_dist = 5000                  
tree_space = 220                 
road_half = 500

scenary_width = 70
scenary_left  = -road_half - scenary_width
scenary_right =  road_half + scenary_width
tree_jitter_x = 25.0
tree_min = 60
tree_max =120
total_boat = 6
ocean_width = 500


safe_lane = 1                       
safe_dist = 2500                   
last_switch = 0
wall_window = 260                   
min_gap = 260                      


coins = []                               
coin_spawn_timer = 0
coin_spawn_interval = (2, 4)         
coin_radius_outer = 16              
coin_radius_inner = 6                 
coin_spin_speed = 180                 
coin_pick_tol_y = 60                  


powerups = []                           
powerup_spawn_timer = 0
powerup_spawn_interval = (8.0, 14.0)
powerup_spin_speed = 140
powerup_duration = 6                  


shield_active = False
shield_time_left = 0

magnet_active = False
magnet_time_left = 0

slow_active = False
slow_time_left = 0
slow_factor = 0.6                        


day_cycle_len = 120.0                     
day_cycle_start = None
clouds = []                               
stars = []                              
cloud_num = 12
star_num = 140
sky_day_range = 0.05, 0.95          
sky_y_span_day = 1200.0             
sky_y_span = 1600.0          
star_spread_x = 2.2    
spawn_interval = (2.5, 4.5)



def GL_Depth():
    glEnable(GL_DEPTH_TEST)


def apply_camera():
 
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    if height != 0:
        aspect = width / float(height)
    else:
        aspect = 1.0
    gluPerspective(camY, aspect, 0.1, 6000.0)

  
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

   
    target_x = car_x
    target_y = car_Y + 120.0
    target_z = 20.0

    if cam_mode == 'third':
       
        theta = math.radians(cam_angle_deg)
        cx = target_x + cam_radius * math.cos(theta)
        cy = target_y - cam_radius * math.sin(theta)
        cz = cam_height
        gluLookAt(cx, cy, cz,  target_x, target_y, target_z,  0, 0, 1)
    else:
      
        eye_x = car_x + 5.0
        eye_y = car_Y + 35.0
        eye_z = car_Z + 30.0
        center_x = eye_x
        center_y = eye_y + 200.0
        center_z = eye_z
        gluLookAt(eye_x, eye_y, eye_z,  center_x, center_y, center_z,  0, 0, 1)


def draw_box(x, y, z, w, h, d, r, g, b):
    glPushMatrix()
    glTranslatef(x, y, z)
    glColor3f(r, g, b)
    glScalef(w, h, d)
    glutSolidCube(1.0)
    glPopMatrix()

def draw_text(x, y, text, size=18):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glColor3f(1.0, 1.0, 1.0)
    glRasterPos2f(x, y)
    font = GLUT_BITMAP_HELVETICA_18 if size == 18 else GLUT_BITMAP_9_BY_15
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)



def draw_car():
    if cam_mode == 'first':
        return
    draw_box(car_x, car_Y, car_Z, 90, 50, 36, 0.25, 0.45, 0.85)
    draw_box(car_x + 5, car_Y, car_Z + 28, 50, 40, 22, 0.9, 0.9, 0.95)

def draw_stripes():
    global road_scroll
    glColor3f(1.0, 1.0, 1.0)
    period = stripe_l + stripe_gap
    offset = -(road_scroll % period)
    for i in range(2):
        sep_x = (i * 2 - 1) * (lane_width * 0.5)
        y = -1500.0 + offset
        while y < 1500.0:
            glBegin(GL_QUADS)
            glVertex3f(sep_x - stripe_h * 0.5, y,            1.0)
            glVertex3f(sep_x + stripe_h * 0.5, y,            1.0)
            glVertex3f(sep_x + stripe_h * 0.5, y + stripe_l, 1.0)
            glVertex3f(sep_x - stripe_h * 0.5, y + stripe_l, 1.0)
            glEnd()
            y += period
    for i in range(2):
        border_x = (i * 2 - 1) * (lane_width * 1.5)
        glBegin(GL_QUADS)
        glVertex3f(border_x - stripe_h * 0.5, -1500, 1.0)
        glVertex3f(border_x + stripe_h * 0.5, -1500, 1.0)
        glVertex3f(border_x + stripe_h * 0.5,  1500, 1.0)
        glVertex3f(border_x - stripe_h * 0.5,  1500, 1.0)
        glEnd()

def _rand_color():
    r, g, b = rng.choice([
        (0.95, 0.65, 0.25),  
        (0.95, 0.35, 0.35),  
        (0.45, 0.90, 0.50),  
        (0.60, 0.60, 0.95), 
    ])
   
    r = min(1.0, max(0.0, r + rng.uniform(-0.10, 0.10)))
    g = min(1.0, max(0.0, g + rng.uniform(-0.10, 0.10)))
    b = min(1.0, max(0.0, b + rng.uniform(-0.10, 0.10)))
    return (r, g, b)


def draw_obstacles():
    for block in obstacles:
        if "color" not in block:
            block["color"] = _rand_color()
        draw_box(block["x"], block["y"], block["z"],
                 block["w"], block["h"], block["d"],
                 *block["color"])


def draw_rain():
    if not rain_enabled:
        return
    glColor3f(0.6, 0.7, 0.95)
    glBegin(GL_LINES)
    for x, y, z in rain_drops:
        glVertex3f(x, y, z)
        glVertex3f(x, y, z - 15.0)
    glEnd()


def draw_coins():
    t = time.time()
    pulse = 0.50 + 0.50 * (0.5 + 0.5 * math.sin(t * 6.0))
    for c in coins:
        glPushMatrix()
        glTranslatef(c["x"], c["y"], c["z"])
        glRotatef(c["spin"], 0, 0, 1)
        glColor3f(0.95, 0.85, 0.25)
        radius = coin_radius_outer
        thickness = radius * 0.30
        glPushMatrix()
        glScalef(radius, radius, thickness)
        gluSphere(gluNewQuadric(), 1.0, 12, 10)
        glPopMatrix()
        glColor3f(1.0, 0.95, 0.45 * pulse)
        segment = 32
        r = radius * 1.02
        glBegin(GL_LINES)
        for k in range(segment):
            a1 = (2.0 * math.pi * k) / segment
            a2 = (2.0 * math.pi * (k + 1)) / segment
            x1 = r * math.cos(a1)
            y1 = r * math.sin(a1)
            x2 = r * math.cos(a2)
            y2 = r * math.sin(a2)
            glVertex3f(x1, y1, 0.0)
            glVertex3f(x2, y2, 0.0)
        glEnd()
        glPopMatrix()


def try_collect_coins():
    global coins_collected
    kept = []
    tol = coin_pick_tol_y
    if magnet_active:
        tol = tol * 2.0
    for coin in coins:
        dx = abs(coin["x"] - car_x)
        dy = abs(coin["y"] - car_Y)
        same_lane = dx < lane_width * 0.25
        close_y = dy < tol
        if same_lane:
            if close_y:
                coins_collected = coins_collected + 1
                continue
        kept.append(coin)
    coins[:] = kept


def draw_powerups():
    for p in powerups:
        glPushMatrix()
        glTranslatef(p["x"], p["y"], p["z"])
        glRotatef(p["spin"], 0, 0, 1)
        if p["type"] == "shield":
            glColor3f(0.3, 0.9, 1.0)   
            gluSphere(gluNewQuadric(), 22.0, 12, 10)
        elif p["type"] == "magnet":
            glColor3f(0.9, 0.3, 0.9)   
            glutSolidCube(36.0)
        else:  
            glColor3f(0.4, 0.5, 1.0)   
            gluCylinder(gluNewQuadric(), 14.0, 14.0, 28.0, 12, 1)
        glPopMatrix()


def try_collect_powerups():
    global shield_active, shield_time_left, magnet_active, magnet_time_left, slow_active, slow_time_left
    kept = []
    for p in powerups:
        same_lane = abs(p["x"] - car_x) < lane_width * 0.25
        close_y = abs(p["y"] - car_Y) < 65.0
        if same_lane and close_y:
            if p["type"] == "shield":
                shield_active = True
                shield_time_left = powerup_duration
            elif p["type"] == "magnet":
                magnet_active = True
                magnet_time_left = powerup_duration
            else: 
                slow_active = True
                slow_time_left = powerup_duration
        else:
            kept.append(p)
    powerups[:] = kept




def draw_environment():
    def loop_path(v, path_len):
        return v % path_len
    def boat_phase(i, spacing, wave, path_len):
        return loop_path(i * spacing + wave, path_len)
    terrain_idx = int(road_scroll // switch_dist) % 3
    y_min = -1500.0
    y_max = 1500.0
    base_offset = road_scroll % tree_space
    first_row_y = y_min - base_offset - tree_space
    rows_visible = int((y_max - y_min) / tree_space) + 3
    if terrain_idx == 2:
        left_water_x = -road_half - ocean_width
        right_water_x = road_half + ocean_width
        glColor3f(0.07, 0.25, 0.55)
        glBegin(GL_QUADS)
        glVertex3f(left_water_x, y_min, 0.0)
        glVertex3f(-road_half, y_min, 0.0)
        glVertex3f(-road_half, y_max, 0.0)
        glVertex3f(left_water_x, y_max, 0.0)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(road_half, y_min, 0.0)
        glVertex3f(right_water_x, y_min, 0.0)
        glVertex3f(right_water_x, y_max, 0.0)
        glVertex3f(road_half, y_max, 0.0)
        glEnd()
        SPAN = (y_max - y_min)
        PATH = 2.0 * SPAN
        BOAT_SPACING = 500.0
        BOAT_SPEED = 0.10
        wave = loop_path(road_scroll * BOAT_SPEED, PATH)
        for i in range(total_boat):
            ph = boat_phase(i, BOAT_SPACING, wave, PATH)
            by = y_min + ph
            by2 = y_max - ph
            draw_box(-road_half - 180.0 - 60.0 * (i % 2), by, 10.0, 110.0, 40.0, 20.0, 0.85, 0.85, 0.90)
            draw_box(road_half + 180.0 + 60.0 * ((i + 1) % 2), by2, 10.0, 110.0, 40.0, 20.0, 0.90, 0.88, 0.85)
    if terrain_idx in (0, 1):
        r = 0
        while r < rows_visible:
            y = first_row_y + r * tree_space
            slot = int((y + base_offset) / tree_space)
            for side in (-1, 1):
                side_id = 0 if side < 0 else 1
                k1 = (slot * 97 + side_id * 131)
                k2 = (slot * 211 + side_id * 17)
                v_pos = (math.sin(k1 * 12.9898) * 43758.5453) % 1.0
                v_hgt = (math.sin(k2 * 12.9898) * 43758.5453) % 1.0
                row_x = (scenary_left if side < 0 else scenary_right) + side * (tree_jitter_x * (v_pos * 2.0 - 1.0))
                h = tree_min + v_hgt * (tree_max - tree_min)
                glPushMatrix()
                glTranslatef(row_x, y, 0.0)
                if terrain_idx == 0:
                    draw_box(0.0, 0.0, h * 0.15, 15.0, 15.0, h * 0.30, 0.35, 0.22, 0.12)
                    draw_box(0.0, 0.0, h * 0.55, 45.0, 45.0, h * 0.25, 0.14, 0.45, 0.18)
                    draw_box(0.0, 0.0, h * 0.85, 35.0, 35.0, h * 0.20, 0.12, 0.38, 0.16)
                else:
                    chooser = (slot + side_id) % 3
                    if chooser != 0:
                        size = 40.0 + v_hgt * 30.0
                        draw_box(0.0, 0.0, size * 0.5, size, size, size, 0.88, 0.80, 0.55)
                    else:
                        draw_box(0.0, 0.0, 55.0, 20.0, 20.0, 110.0, 0.20, 0.55, 0.30)
                        draw_box(-18.0, 0.0, 80.0, 12.0, 12.0, 45.0, 0.20, 0.55, 0.30)
                        draw_box(18.0, 0.0, 65.0, 12.0, 12.0, 45.0, 0.20, 0.55, 0.30)
                glPopMatrix()
            r += 1


def draw_sky_effects():
    t = (time.time() - day_cycle_start) % day_cycle_len if day_cycle_start else 0.0
    frac = t / day_cycle_len
    lo, hi = sky_day_range
    is_day = (lo <= frac <= hi)

    if is_day:
      
        for cl in clouds:
            drift = (road_scroll * 0.15)
            y = ((cl["base_y"] + drift) + sky_y_span_day * 0.5) % sky_y_span_day - sky_y_span_day * 0.5
            x = cl["x"]
            z = cl["z"]
            wob = 1.0 + 0.06 * math.sin((time.time() + cl["phase"]) * 1.2)

            glPushMatrix()
            glTranslatef(x, y, z)
            glScalef(wob, wob, wob)

           
            glColor3f(0.95, 0.95, 0.98)
            gluSphere(gluNewQuadric(), 36.0, 12, 10)

            glTranslatef(28.0, 6.0, -8.0)
            glColor3f(0.92, 0.92, 0.97)
            gluSphere(gluNewQuadric(), 28.0, 10, 8)

            glTranslatef(-56.0, 8.0, 4.0)
            glColor3f(0.90, 0.90, 0.96)
            gluSphere(gluNewQuadric(), 24.0, 10, 8)

            glPopMatrix()
    else:
        
        glPointSize(2)
        glBegin(GL_POINTS)
        for sx, sy, ph, spd in stars:
            drift = (road_scroll * 0.08)
            y = ((sy + drift) + sky_y_span * 0.5) % sky_y_span - sky_y_span * 0.5
            tw = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(time.time() * spd + ph))
            glColor3f(tw, tw, tw)
            glVertex3f(sx * star_spread_x, y, 1200.0)
        glEnd()



def switch_safe_lane():
    global safe_lane, last_switch
    if (road_scroll - last_switch) < safe_dist:
        return
    safe_lane = (safe_lane + rng.choice((1, 2))) % 3
    last_switch = road_scroll

def take_near_lane(y_spawn):
    taken = set()
    for block in obstacles:
        dy = abs(block["y"] - y_spawn)
        if dy < wall_window:
            closest_lane = 0
            closest_dist = abs(block["x"] - list_lane[0])
            for i in range(1, 3):
                dist = abs(block["x"] - list_lane[i])
                if dist < closest_dist:
                    closest_lane = i
                    closest_dist = dist
            taken.add(closest_lane)
    return taken


def same_lane_spacing(lane_idx, y_spawn):
    lane_x = list_lane[lane_idx]
    for block in obstacles:
        if abs(block["x"] - lane_x) < lane_width * 0.25:
            if abs(block["y"] - y_spawn) < min_gap:
                return False
    return True


def spawn_obstacle_simple_safe(y_spawn):
    taken = take_near_lane(y_spawn)
    if len(taken) >= 2:
        return False

    candidates = []
    for i in range(3):
        if i != safe_lane and i not in taken:
            candidates.append(i)

    if not candidates:
        return False

    rng.shuffle(candidates)
    lane_idx = None

    for i in candidates:
        if same_lane_spacing(i, y_spawn):
            lane_idx = i
            break
    if lane_idx is None:
        return False

    if rng.random() < 0.6:
        w, h, d = (90.0, 50.0, 36.0)
    else:
        w, h, d = (70.0, 40.0, 30.0)
    z = d * 0.5 + 2.0

    obstacles.append({
        "x": list_lane[lane_idx],
        "y": y_spawn,
        "z": z,
        "w": w,
        "h": h,
        "d": d,
        "color": _rand_color(),  
    })
    return True


COIN_CLEAR_Y = 120.0
COIN_CLEAR_Y_COIN = 90.0

def obstacle_near(lane_idx, y, tol=COIN_CLEAR_Y):
    lane_x = list_lane[lane_idx]
    for block in obstacles:
        if abs(block["x"] - lane_x) < (lane_width * 0.25) and abs(block["y"] - y) < tol:
            return True
    return False

def coin_near(lane_idx, y, tol=COIN_CLEAR_Y_COIN):
    lane_x = list_lane[lane_idx]
    for c in coins:
        if abs(c["x"] - lane_x) < (lane_width * 0.25) and abs(c["y"] - y) < tol:
            return True
    return False

def spawn_coin_safe(y_spawn, attempts=3):
    for attempt in range(attempts):
        taken = take_near_lane(y_spawn)
        candidates = []
        for lane in range(3):
            if lane not in taken:
                candidates.append(lane)
        if not candidates:
            candidates = [0, 1, 2]
        rng.shuffle(candidates)
        for j in candidates:
            if obstacle_near(j, y_spawn):
                continue
            if coin_near(j, y_spawn):
                continue
            coins.append({
                "x": list_lane[j],
                "y": y_spawn,
                "z": 20.0,
                "spin": rng.uniform(0, 360)
            })
            return True
        y_spawn += rng.uniform(40.0, 90.0)
    return False


def _lane_has_powerup_near(lane_idx, y, tol=120.0):
    lane_x = list_lane[lane_idx]
    for p in powerups:
        if abs(p["x"] - lane_x) < lane_width * 0.25 and abs(p["y"] - y) < tol:
            return True
    return False

def spawn_powerup_safe(y_spawn, attempts=3):
    types = ["shield", "magnet", "slow"]
    for _ in range(attempts):
        taken = take_near_lane(y_spawn)
        candidates = [i for i in range(3) if i not in taken]
        if not candidates:
            candidates = [0, 1, 2]
        rng.shuffle(candidates)
        for lane_idx in candidates:
            if obstacle_near(lane_idx, y_spawn, tol=150.0) or _lane_has_powerup_near(lane_idx, y_spawn):
                continue
            t = rng.choice(types)
            powerups.append({"x": list_lane[lane_idx], "y": y_spawn, "z": 24.0, "type": t, "spin": rng.uniform(0, 360)})
            return True
        y_spawn += rng.uniform(60.0, 120.0)
    return False


def reset_game(full=True):
    global obstacles, coins, powerups, road_scroll, scroll_speed, spawn_timer
    global score_start_time, current_score, total_score, coins_collected, game_over, paused
    global rain_drops, coin_spawn_timer, powerup_spawn_timer
    global shield_active, shield_time_left, magnet_active, magnet_time_left, slow_active, slow_time_left
    global day_cycle_start, clouds, stars

    obstacles = []
    coins = []
    powerups = []
    road_scroll = 0.0
    scroll_speed = base_speed
    spawn_timer = 0.0
    coin_spawn_timer = 0.0
    powerup_spawn_timer = 0.0
    current_score = 0.0
    total_score = 0.0
    coins_collected = 0
    game_over = False
    paused = False

    shield_active = False; shield_time_left = 0.0
    magnet_active = False; magnet_time_left = 0.0
    slow_active = False; slow_time_left = 0.0

    rain_drops = []
    for i in range(num_drops):
        rx = rng.uniform(-rain_area_x, rain_area_x)
        ry = rng.uniform(-rain_area_y, rain_area_y)
        rz = rng.uniform(0, rain_area_z)
        rain_drops.append((rx, ry, rz))

    day_cycle_start = time.time()

    clouds = []
    for j in range(cloud_num):
        cx = rng.uniform(-road_half - 350, road_half + 350)
        base_y = rng.uniform(-2000, 2000)
        cz = rng.uniform(650, 900)
        phase = rng.uniform(0, 10)
        clouds.append({"x": cx, "base_y": base_y, "z": cz, "phase": phase})

    stars = []
    for k in range(star_num):
        sx = rng.uniform(-road_half - 400, road_half + 400)
        sy = rng.uniform(-2500, 2500)
        sa = rng.uniform(0, 6.28)
        sr = rng.uniform(1.5, 3.2)
        stars.append((sx, sy, sa, sr))

    if full:
        score_start_time = time.time()


def spawn_obstacle():
    if rng.random() > 0.45:   
        return
    lane = rng.choice(list_lane)
    if rng.random() < 0.6:
        w, h, d = 90.0, 50.0, 36.0
    else:
        w, h, d = 70.0, 40.0, 30.0
    z = d * 0.5 + 2.0
    y0 = 1600.0 + rng.uniform(0.0, 250.0)
    obstacles.append({"x": lane, "y": y0, "z": z, "w": w, "h": h, "d": d})


def aabb_collision(ax, ay, aw,  bx, by, bw, y_tol=55.0):
  
    same_lane = abs(ax - bx) < lane_width * 0.25
    close_y = abs(ay - by) < y_tol
    return same_lane and close_y


def update_game(dt): 
    global road_scroll, scroll_speed, spawn_timer, coin_spawn_timer, powerup_spawn_timer
    global game_over, current_score, total_score, best_score, rain_drops
    global shield_active, shield_time_left, magnet_active, magnet_time_left, slow_active, slow_time_left

    if paused or game_over:
        return

    scroll_speed += speed_ramp
    if scroll_speed > max_speed:
        scroll_speed = max_speed
    move_speed = scroll_speed
    if slow_active:
        move_speed = scroll_speed * slow_factor
    road_scroll += move_speed

    kept_blocks = []
    for i in range(len(obstacles)):
        block = obstacles[i]
        block["y"] -= move_speed
        if block["y"] > -1700.0:
            kept_blocks.append(block)
    obstacles[:] = kept_blocks

    kept_coins = []
    for j in range(len(coins)):
        c = coins[j]
        if magnet_active:
            if abs(c["y"] - car_Y) < 250.0:
                c["x"] += 0.20 * (car_x - c["x"])
        c["y"] -= move_speed
        c["spin"] = (c["spin"] + coin_spin_speed * dt) % 360.0
        if c["y"] > -1700.0:
            kept_coins.append(c)
    coins[:] = kept_coins

    kept_powerups = []
    for k in range(len(powerups)):
        p = powerups[k]
        p["y"] -= move_speed
        p["spin"] = (p["spin"] + powerup_spin_speed * dt) % 360.0
        if p["y"] > -1700.0:
            kept_powerups.append(p)
    powerups[:] = kept_powerups

    spawn_timer -= dt
    if spawn_timer <= 0.0:
        switch_safe_lane()
        y_spawn = 1600.0 + rng.uniform(0.0, 250.0)
        spawn_obstacle_simple_safe(y_spawn)
        spawn_timer = rng.uniform(*spawn_interval)

    coin_spawn_timer -= dt
    if coin_spawn_timer <= 0.0:
        y_coin = 1600.0 + rng.uniform(0.0, 250.0)
        spawn_coin_safe(y_coin)
        coin_spawn_timer = rng.uniform(*coin_spawn_interval)

    powerup_spawn_timer -= dt
    if powerup_spawn_timer <= 0.0:
        y_pu = 1600.0 + rng.uniform(0.0, 250.0)
        spawn_powerup_safe(y_pu)
        powerup_spawn_timer = rng.uniform(*powerup_spawn_interval)

    if not shield_active:
        for i in range(len(obstacles)):
            block = obstacles[i]
            if aabb_collision(car_x, car_Y, 90.0, block["x"], block["y"], block["w"]):
                game_over = True
                if total_score > best_score:
                    best_score = total_score
                break
    else:
        hit_idx = -1
        for i in range(len(obstacles)):
            block = obstacles[i]
            if aabb_collision(car_x, car_Y, 90.0, block["x"], block["y"], block["w"]):
                hit_idx = i
                break
        if hit_idx != -1:
            obstacles.pop(hit_idx)
            shield_active = False
            shield_time_left = 0.0

    try_collect_coins()
    try_collect_powerups()

    if shield_active:
        shield_time_left -= dt
        if shield_time_left <= 0.0:
            shield_active = False
            shield_time_left = 0.0
    if magnet_active:
        magnet_time_left -= dt
        if magnet_time_left <= 0.0:
            magnet_active = False
            magnet_time_left = 0.0
    if slow_active:
        slow_time_left -= dt
        if slow_time_left <= 0.0:
            slow_active = False
            slow_time_left = 0.0

    if score_start_time:
        current_score = time.time() - score_start_time
    else:
        current_score = 0.0
    total_score = int(current_score) + coins_collected * coin_value

    if rain_enabled:
        new_drops = []
        fall = rain_speed * dt
        for i in range(len(rain_drops)):
            x, y, z = rain_drops[i]
            z = z - fall
            if z < 0:
                z = rain_area_z
                x = rng.uniform(-rain_area_x, rain_area_x)
                y = rng.uniform(-rain_area_y, rain_area_y)
            new_drops.append((x, y, z))
        rain_drops = new_drops




def reshape(w, h):
    global width, height
    width, height = max(1, w), max(1, h)
    glViewport(0, 0, width, height)


def keyboard(key, x, y):
    global lane_index, car_x, rain_enabled, fog_enabled
    if isinstance(key, (bytes, bytearray)):
        k = key.decode("utf-8").lower()
    else:
        k = str(key).lower()


    if k == 'a':
        lane_index = max(0, lane_index - 1)
        car_x = list_lane[lane_index]
    elif k == 'd':
        lane_index = min(2, lane_index + 1)
        car_x = list_lane[lane_index]
    elif k == 'f':
        rain_enabled = not rain_enabled
    elif k == 'p':
        toggle_pause()
    elif k == 'r':
        restart()
    elif k in ('q', '\x1b'):
        sys.exit(0)



def special(key, x, y):  
    global cam_angle_deg, cam_height
    if key == GLUT_KEY_LEFT:
        cam_angle_deg = (cam_angle_deg - cam_angle_step) % 360.0
    elif key == GLUT_KEY_RIGHT:
        cam_angle_deg = (cam_angle_deg + cam_angle_step) % 360.0
    elif key == GLUT_KEY_UP:
        cam_height = min(cam_height_max, cam_height + cam_height_step)
    elif key == GLUT_KEY_DOWN:
        cam_height = max(cam_height_min, cam_height - cam_height_step)

def mouse(button, state, x, y):
    global cam_mode
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if cam_mode == 'third':
            cam_mode = 'first'
        else:
            cam_mode = 'third'


def toggle_pause():
 
    global paused
    if not game_over:
        paused = not paused

def restart():
    global score_start_time, last_frame_time, best_score
    best_score = max(best_score, total_score)
    reset_game(full=True)
    score_start_time = time.time()
    last_frame_time = time.time()

def idle():
    global last_frame_time
    now = time.time()
    if last_frame_time is None:
        last_frame_time = now
    dt = max(0.0, min(0.05, now - last_frame_time))  
    last_frame_time = now
    update_game(dt)
    glutPostRedisplay()
def showScreen():
    glClearColor(0.06, 0.07, 0.11, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glViewport(0, 0, width, height)
    apply_camera()
    draw_sky_effects()
    glColor3f(0.13, 0.15, 0.18)
    glBegin(GL_QUADS)
    glVertex3f(-500, -1500, 0)
    glVertex3f( 500, -1500, 0)
    glVertex3f( 500,  1500, 0)
    glVertex3f(-500,  1500, 0)
    glEnd()

    draw_stripes()
    draw_environment()
    draw_obstacles()
    draw_car()
    draw_coins()
    draw_powerups()
    draw_rain()

    draw_text(20, height - 30, f"Speed: {scroll_speed:0.1f}{' (SLOW)' if slow_active else ''}")
    draw_text(20, height - 60, f"Time:  {current_score:0.1f}s   Score: {coins_collected}   Total: {total_score}")
    draw_text(20, height - 90, f"Best:  {best_score:0.1f}")
    terr_name = ["Forest", "Desert", "Ocean"][int(road_scroll // switch_dist) % 3]
    pu_txt = []
    if shield_active: pu_txt.append(f"Shield {shield_time_left:0.1f}s")
    if magnet_active: pu_txt.append(f"Magnet {magnet_time_left:0.1f}s")
    if slow_active:   pu_txt.append(f"Slow {slow_time_left:0.1f}s")
    draw_text(20, height - 120, f"{' | '.join(pu_txt) if pu_txt else 'No Power-ups active'}")
    draw_text(20, height - 150, f"Rain: {'ON' if rain_enabled else 'OFF'}  | Cam: {cam_mode.title()} | Terrain: {terr_name}")

    if paused:
        draw_text(width * 0.45, height * 0.55, "PAUSED")
        draw_text(width * 0.37, height * 0.5, "Press P to Resume, R to Restart")
    if game_over:
        draw_text(width * 0.43, height * 0.55, "GAME OVER")
        draw_text(width * 0.36, height * 0.5, "Press R to Restart, ESC/Q to Quit")

    glutSwapBuffers()    


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(width, height)
    glutInitWindowPosition(60, 40)
    glutCreateWindow(b"Endless Racing Game")

    GL_Depth()  

    
    reset_game(full=True)
    global score_start_time, last_frame_time
    score_start_time = time.time()
    last_frame_time = time.time()

    glutDisplayFunc(showScreen)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special)
    glutMouseFunc(mouse)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()