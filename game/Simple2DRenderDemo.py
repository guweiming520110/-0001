#!/usr/bin/env python3
"""
简单2D渲染演示 - 结合马里奥移动系统
使用Pygame实现基本的2D渲染
"""

import pygame
import sys
import math
import time

# 初始化Pygame
pygame.init()

# 屏幕尺寸
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# 颜色定义
COLORS = {
    'black': (0, 0, 0),
    'white': (255, 255, 255),
    'red': (255, 0, 0),
    'green': (0, 255, 0),
    'blue': (0, 0, 255),
    'yellow': (255, 255, 0),
    'cyan': (0, 255, 255),
    'magenta': (255, 0, 255),
    'gray': (128, 128, 128),
    'dark_gray': (64, 64, 64),
    'light_gray': (192, 192, 192),
    'sky_blue': (135, 206, 235),
    'grass_green': (124, 252, 0),
    'brown': (139, 69, 19),
    'mario_red': (227, 38, 54),
    'mario_blue': (0, 120, 215),
    'mario_skin': (255, 203, 164)
}

class Vec2:
    """2D向量类"""
    def __init__(self, x=0.0, y=0.0):
        self.x = x
        self.y = y
    
    def __add__(self, other):
        return Vec2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other):
        return Vec2(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar):
        return Vec2(self.x * scalar, self.y * scalar)
    
    def __str__(self):
        return f"({self.x:.2f}, {self.y:.2f})"
    
    def length(self):
        return math.sqrt(self.x * self.x + self.y * self.y)
    
    def normalized(self):
        length = self.length()
        if length > 0.0:
            return Vec2(self.x / length, self.y / length)
        return Vec2(0.0, 0.0)

class MarioPhysics:
    """马里奥物理参数"""
    def __init__(self):
        self.walk_speed = 300.0  # 像素/秒
        self.run_speed = 500.0   # 像素/秒
        self.jump_force = 600.0  # 像素/秒
        self.gravity = 1500.0    # 像素/秒²
        self.max_fall_speed = 800.0  # 像素/秒
        self.acceleration = 2000.0   # 像素/秒²
        self.deceleration = 2500.0   # 像素/秒²
        self.air_control = 0.5
        self.friction = 10.0

class Mario:
    """马里奥角色类（适配2D渲染）"""
    def __init__(self, position=Vec2(400, 300)):
        self.position = position
        self.velocity = Vec2(0.0, 0.0)
        self.physics = MarioPhysics()
        
        self.is_on_ground = True
        self.jump_pressed = False
        self.can_double_jump = True
        self.target_velocity_x = 0.0
        
        # 渲染属性
        self.width = 40
        self.height = 60
        self.color = COLORS['mario_red']
        self.face_color = COLORS['mario_skin']
        self.hat_color = COLORS['mario_red']
        self.overalls_color = COLORS['mario_blue']
        
        # 动画状态
        self.animation_frame = 0
        self.animation_timer = 0.0
        self.direction = 1  # 1=右, -1=左
        self.is_running = False
        self.is_jumping = False
        self.is_crouching = False
        
        # 地面高度（屏幕底部）
        self.ground_level = SCREEN_HEIGHT - 100
    
    def update(self, delta_time):
        """更新马里奥状态"""
        # 应用重力
        if not self.is_on_ground:
            self.velocity.y += self.physics.gravity * delta_time
            if self.velocity.y > self.physics.max_fall_speed:
                self.velocity.y = self.physics.max_fall_speed
        else:
            self.velocity.y = 0.0
        
        # 水平移动
        self._update_horizontal_movement(delta_time)
        
        # 更新位置
        self.position = self.position + self.velocity * delta_time
        
        # 地面检测
        if self.position.y >= self.ground_level - self.height:
            self.position.y = self.ground_level - self.height
            self.is_on_ground = True
            self.can_double_jump = True
            self.is_jumping = False
        else:
            self.is_on_ground = False
            self.is_jumping = self.velocity.y < 0
        
        # 更新方向
        if self.velocity.x > 10.0:
            self.direction = 1
            self.is_running = abs(self.velocity.x) > self.physics.walk_speed * 0.7
        elif self.velocity.x < -10.0:
            self.direction = -1
            self.is_running = abs(self.velocity.x) > self.physics.walk_speed * 0.7
        else:
            self.is_running = False
        
        # 重置跳跃状态
        self.jump_pressed = False
        
        # 更新动画
        self._update_animation(delta_time)
        
        # 屏幕边界检查
        if self.position.x < 0:
            self.position.x = 0
            self.velocity.x = 0
        elif self.position.x > SCREEN_WIDTH - self.width:
            self.position.x = SCREEN_WIDTH - self.width
            self.velocity.x = 0
    
    def _update_horizontal_movement(self, delta_time):
        """更新水平移动"""
        current_accel = self.physics.acceleration if self.is_on_ground else self.physics.acceleration * self.physics.air_control
        current_decel = self.physics.deceleration if self.is_on_ground else self.physics.deceleration * self.physics.air_control
        
        # 向目标速度加速
        if abs(self.target_velocity_x - self.velocity.x) > 10.0:
            accel = current_accel if self.target_velocity_x > self.velocity.x else -current_accel
            self.velocity.x += accel * delta_time
            
            # 防止过冲
            if (accel > 0 and self.velocity.x > self.target_velocity_x) or \
               (accel < 0 and self.velocity.x < self.target_velocity_x):
                self.velocity.x = self.target_velocity_x
        else:
            # 减速到停止
            if abs(self.velocity.x) > 10.0:
                decel = -current_decel if self.velocity.x > 0 else current_decel
                self.velocity.x += decel * delta_time
                
                # 防止振荡
                if (decel < 0 and self.velocity.x < 0) or (decel > 0 and self.velocity.x > 0):
                    self.velocity.x = 0.0
            else:
                self.velocity.x = 0.0
        
        # 地面摩擦
        if self.is_on_ground and abs(self.target_velocity_x) < 10.0:
            self.velocity.x *= (1.0 - self.physics.friction * delta_time)
            if abs(self.velocity.x) < 10.0:
                self.velocity.x = 0.0
    
    def _update_animation(self, delta_time):
        """更新动画"""
        self.animation_timer += delta_time
        
        # 行走/奔跑动画（每0.1秒更新一帧）
        if self.is_on_ground and abs(self.velocity.x) > 50.0:
            if self.animation_timer >= 0.1:
                self.animation_timer = 0.0
                self.animation_frame = (self.animation_frame + 1) % 4
        else:
            self.animation_frame = 0
    
    def move_left(self, running=False):
        """向左移动"""
        target_speed = -self.physics.run_speed if running else -self.physics.walk_speed
        self.target_velocity_x = target_speed
    
    def move_right(self, running=False):
        """向右移动"""
        target_speed = self.physics.run_speed if running else self.physics.walk_speed
        self.target_velocity_x = target_speed
    
    def stop_moving(self):
        """停止移动"""
        self.target_velocity_x = 0.0
    
    def jump(self):
        """跳跃"""
        if self.is_on_ground:
            self.velocity.y = -self.physics.jump_force
            self.is_on_ground = False
            self.is_jumping = True
            self.jump_pressed = True
            return True
        elif self.can_double_jump and not self.jump_pressed:
            self.velocity.y = -self.physics.jump_force * 0.8
            self.can_double_jump = False
            self.is_jumping = True
            self.jump_pressed = True
            return True
        return False
    
    def crouch(self, crouching):
        """蹲下"""
        self.is_crouching = crouching and self.is_on_ground
        if self.is_crouching:
            self.height = 40
            self.velocity.x *= 0.5
        else:
            self.height = 60
    
    def draw(self, screen):
        """绘制马里奥"""
        x = int(self.position.x)
        y = int(self.position.y)
        width = self.width
        height = self.height
        
        # 根据方向调整绘制
        flip = self.direction == -1
        
        # 身体（红色）
        body_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(screen, self.color, body_rect)
        
        # 背带裤（蓝色）
        overalls_width = width * 0.6
        overalls_height = height * 0.7
        overalls_x = x + (width - overalls_width) / 2
        overalls_y = y + height * 0.2
        overalls_rect = pygame.Rect(overalls_x, overalls_y, overalls_width, overalls_height)
        pygame.draw.rect(screen, self.overalls_color, overalls_rect)
        
        # 头部（肤色）
        head_radius = width * 0.4
        head_x = x + width // 2
        head_y = y - head_radius // 2
        pygame.draw.circle(screen, self.face_color, (head_x, head_y), int(head_radius))
        
        # 帽子（红色）
        hat_width = width * 0.8
        hat_height = height * 0.15
        hat_x = x + (width - hat_width) / 2
        hat_y = y - head_radius
        hat_rect = pygame.Rect(hat_x, hat_y, hat_width, hat_height)
        pygame.draw.rect(screen, self.hat_color, hat_rect)
        
        # 帽子装饰（白色圆圈）
        if not flip:
            pygame.draw.circle(screen, COLORS['white'], (hat_x + hat_width - 10, hat_y + hat_height // 2), 8)
        else:
            pygame.draw.circle(screen, COLORS['white'], (hat_x + 10, hat_y + hat_height // 2), 8)
        
        # 眼睛（根据方向）
        eye_radius = 4
        if not flip:  # 向右看
            pygame.draw.circle(screen, COLORS['white'], (head_x + 8, head_y - 5), eye_radius)
            pygame.draw.circle(screen, COLORS['black'], (head_x + 10, head_y - 5), eye_radius // 2)
        else:  # 向左看
            pygame.draw.circle(screen, COLORS['white'], (head_x - 8, head_y - 5), eye_radius)
            pygame.draw.circle(screen, COLORS['black'], (head_x - 10, head_y - 5), eye_radius // 2)
        
        # 嘴巴
        mouth_y = head_y + 10
        if self.is_jumping:
            # 跳跃时张嘴
            pygame.draw.arc(screen, COLORS['black'], 
                           (head_x - 10, mouth_y - 5, 20, 10), 
                           0, math.pi, 2)
        else:
            # 正常微笑
            pygame.draw.arc(screen, COLORS['black'], 
                           (head_x - 10, mouth_y, 20, 10), 
                           math.pi, 2 * math.pi, 2)
        
        # 手臂（根据动画帧）
        arm_length = width * 0.4
        arm_thickness = 6
        
        if self.is_running or self.animation_frame > 0:
            # 奔跑动画
            arm_angle = 45 * (1 if self.animation_frame % 2 == 0 else -1)
        elif self.is_jumping:
            # 跳跃姿势
            arm_angle = 30
        else:
            # 站立姿势
            arm_angle = 0
        
        # 左臂
        arm_x = x + width // 2
        arm_y = y + height * 0.3
        end_x = arm_x + arm_length * math.cos(math.radians(180 - arm_angle)) * (-1 if flip else 1)
        end_y = arm_y + arm_length * math.sin(math.radians(180 - arm_angle))
        pygame.draw.line(screen, self.face_color, 
                        (arm_x, arm_y), (end_x, end_y), 
                        arm_thickness)
        
        # 右臂
        end_x = arm_x + arm_length * math.cos(math.radians(arm_angle)) * (-1 if flip else 1)
        end_y = arm_y + arm_length * math.sin(math.radians(arm_angle))
        pygame.draw.line(screen, self.face_color, 
                        (arm_x, arm_y), (end_x, end_y), 
                        arm_thickness)
        
        # 腿（根据动画帧）
        leg_length = height * 0.4
        leg_thickness = 8
        leg_x = x + width // 2
        
        if self.is_running or self.animation_frame > 0:
            # 奔跑动画
            left_leg_angle = 30 * (1 if self.animation_frame % 2 == 0 else -1)
            right_leg_angle = -left_leg_angle
        elif self.is_crouching:
            # 蹲下姿势
            left_leg_angle = 90
            right_leg_angle = 90
            leg_length = height * 0.3
        else:
            # 站立姿势
            left_leg_angle = 0
            right_leg_angle = 0
        
        # 左腿
        leg_start_y = y + height
        left_end_x = leg_x + leg_length * math.cos(math.radians(270 - left_leg_angle)) * (1 if flip else -1)
        left_end_y = leg_start_y + leg_length * math.sin(math.radians(270 - left_leg_angle))
        pygame.draw.line(screen, self.overalls_color, 
                        (leg_x, leg_start_y), (left_end_x, left_end_y), 
                        leg_thickness)
        
        # 右腿
        right_end_x = leg_x + leg_length * math.cos(math.radians(270 - right_leg_angle)) * (1 if flip else -1)
        right_end_y = leg_start_y + leg_length * math.sin(math.radians(270 - right_leg_angle))
        pygame.draw.line(screen, self.overalls_color, 
                        (leg_x, leg_start_y), (right_end_x, right_end_y), 
                        leg_thickness)

class Simple2DRenderDemo:
    """简单2D渲染演示"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("超级玛丽：像素复兴 - 2D渲染演示")
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # 创建马里奥
        self.mario = Mario(Vec2(SCREEN_WIDTH // 2, 300))
        
        # 地面
        self.ground_y = SCREEN_HEIGHT - 100
        self.ground_color = COLORS['grass_green']
        
        # 天空
        self.sky_color = COLORS['sky_blue']
        
        # 云朵
        self.clouds = [
            {'x': 200, 'y': 100, 'speed': 20},
            {'x': 500, 'y': 150, 'speed': 30},
            {'x': 800, 'y': 80, 'speed': 25},
            {'x': 1100, 'y': 120, 'speed': 35}
        ]
        
        # 砖块
        self.bricks = []
        for i in range(10):
            self.bricks.append({
                'x': 100 + i * 70,
                'y': self.ground_y - 80,
                'width': 60,
                'height': 30,
                'color': COLORS['brown']
            })
        
        # 问号砖块
        self.question_blocks = [
            {'x': 300, 'y': self.ground_y - 160, 'active': True},
            {'x': 450, 'y': self.ground_y - 160, 'active': True},
            {'x': 600, 'y': self.ground_y - 160, 'active': True}
        ]
        
        # 控制说明
        self.controls = [
            "控制说明:",
            "← → : 左右移动",
            "Shift + ← → : 奔跑",
            "空格 : 跳跃/二段跳",
            "S : 蹲下",
            "R : 重置位置",
            "ESC : 退出"
        ]
        
        # 统计数据
        self.frame_count = 0
        self.fps = 0
        self.last_fps_time = time.time()
        
        # 调试信息
        self.show_debug = True
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r:
                    # 重置马里奥位置
                    self.mario = Mario(Vec2(SCREEN_WIDTH // 2, 300))
                elif event.key == pygame.K_d:
                    # 切换调试信息
                    self.show_debug = not self.show_debug
                elif event.key == pygame.K_s:
                    self.mario.crouch(True)
                elif event.key == pygame.K_SPACE:
                    if self.mario.jump():
                        # 播放跳跃音效（这里用控制台输出代替）
                        print("💨 跳跃!")
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_s:
                    self.mario.crouch(False)
        
        # 处理持续按键
        keys = pygame.key.get_pressed()
        
        # 左右移动
        moving_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        moving_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        
        if moving_left and moving_right:
            self.mario.stop_moving()
        elif moving_left:
            self.mario.move_left(running)
        elif moving_right:
            self.mario.move_right(running)
        else:
            self.mario.stop_moving()
    
    def update(self, delta_time):
        """更新游戏状态"""
        # 更新马里奥
        self.mario.update(delta_time)
        
        # 更新云朵
        for cloud in self.clouds:
            cloud['x'] += cloud['speed'] * delta_time
            if cloud['x'] > SCREEN_WIDTH + 100:
                cloud['x'] = -100
        
        # 更新FPS计数
        self.frame_count += 1
        current_time = time.time()
        if current_time - self.last_fps_time >= 1.0:
            self.fps = self.frame_count
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def draw_background(self):
        """绘制背景"""
        # 天空
        self.screen.fill(self.sky_color)
        
        # 云朵
        for cloud in self.clouds:
            # 云朵主体
            cloud_x = int(cloud['x'])
            cloud_y = int(cloud['y'])
            
            # 绘制多个圆圈组成云朵
            pygame.draw.circle(self.screen, COLORS['white'], (cloud_x, cloud_y), 25)
            pygame.draw.circle(self.screen, COLORS['white'], (cloud_x + 20, cloud_y - 10), 20)
            pygame.draw.circle(self.screen, COLORS['white'], (cloud_x + 40, cloud_y), 25)
            pygame.draw.circle(self.screen, COLORS['white'], (cloud_x + 20, cloud_y + 10), 20)
        
        # 远处山脉
        mountain_points = [
            (0, self.ground_y),
            (200, self.ground_y - 150),
            (400, self.ground_y - 100),
            (600, self.ground_y - 180),
            (800, self.ground_y - 120),
            (1000, self.ground_y - 160),
            (1200, self.ground_y - 100),
            (SCREEN_WIDTH, self.ground_y),
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            (0, SCREEN_HEIGHT)
        ]
        pygame.draw.polygon(self.screen, COLORS['dark_gray'], mountain_points)
        
        # 地面
        ground_rect = pygame.Rect(0, self.ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - self.ground_y)
        pygame.draw.rect(self.screen, self.ground_color, ground_rect)
        
        # 地面纹理（草）
        for i in range(0, SCREEN_WIDTH, 20):
            grass_height = 10
            grass_points = [
                (i, self.ground_y),
                (i + 10, self.ground_y - grass_height),
                (i + 20, self.ground_y)
            ]
            pygame.draw.polygon(self.screen, COLORS['green'], grass_points)
    
    def draw_environment(self):
        """绘制环境物体"""
        # 砖块
        for brick in self.bricks:
            brick_rect = pygame.Rect(brick['x'], brick['y'], brick['width'], brick['height'])
            pygame.draw.rect(self.screen, brick['color'], brick_rect)
            
            # 砖块纹理
            pygame.draw.rect(self.screen, COLORS['dark_gray'], brick_rect, 2)
            pygame.draw.line(self.screen, COLORS['dark_gray'], 
                            (brick['x'] + brick['width'] // 2, brick['y']),
                            (brick['x'] + brick['width'] // 2, brick['y'] + brick['height']), 2)
            pygame.draw.line(self.screen, COLORS['dark_gray'], 
                            (brick['x'], brick['y'] + brick['height'] // 2),
                            (brick['x'] + brick['width'], brick['y'] + brick['height'] // 2), 2)
        
        # 问号砖块
        for block in self.question_blocks:
            block_rect = pygame.Rect(block['x'], block['y'], 60, 30)
            
            # 砖块颜色
            block_color = COLORS['yellow'] if block['active'] else COLORS['gray']
            pygame.draw.rect(self.screen, block_color, block_rect)
            pygame.draw.rect(self.screen, COLORS['dark_gray'], block_rect, 2)
            
            # 问号标记
            if block['active']:
                question_text = self.small_font.render("?", True, COLORS['black'])
                text_rect = question_text.get_rect(center=(block['x'] + 30, block['y'] + 15))
                self.screen.blit(question_text, text_rect)
        
        # 管道
        pipe_width = 80
        pipe_height = 120
        pipe_x = 900
        pipe_y = self.ground_y - pipe_height
        
        # 管道顶部
        top_rect = pygame.Rect(pipe_x, pipe_y, pipe_width, 30)
        pygame.draw.rect(self.screen, COLORS['green'], top_rect)
        pygame.draw.rect(self.screen, COLORS['dark_gray'], top_rect, 2)
        
        # 管道主体
        body_rect = pygame.Rect(pipe_x + 10, pipe_y + 30, pipe_width - 20, pipe_height - 30)
        pygame.draw.rect(self.screen, COLORS['green'], body_rect)
        pygame.draw.rect(self.screen, COLORS['dark_gray'], body_rect, 2)
    
    def draw_ui(self):
        """绘制用户界面"""
        # 标题
        title_text = self.font.render("超级玛丽：像素复兴 - 2D渲染演示", True, COLORS['white'])
        self.screen.blit(title_text, (20, 20))
        
        # 控制说明
        for i, text in enumerate(self.controls):
            control_text = self.small_font.render(text, True, COLORS['white'])
            self.screen.blit(control_text, (20, 70 + i * 25))
        
        # 马里奥状态
        status_lines = [
            f"位置: ({self.mario.position.x:.1f}, {self.mario.position.y:.1f})",
            f"速度: ({self.mario.velocity.x:.1f}, {self.mario.velocity.y:.1f})",
            f"状态: {'在地面' if self.mario.is_on_ground else '空中'}",
            f"方向: {'右' if self.mario.direction == 1 else '左'}",
            f"动作: {'奔跑' if self.mario.is_running else '行走' if abs(self.mario.velocity.x) > 10 else '站立'}",
            f"跳跃: {'是' if self.mario.is_jumping else '否'}",
            f"蹲下: {'是' if self.mario.is_crouching else '否'}",
            f"二段跳: {'可用' if self.mario.can_double_jump else '已用'}"
        ]
        
        for i, line in enumerate(status_lines):
            status_text = self.small_font.render(line, True, COLORS['white'])
            self.screen.blit(status_text, (SCREEN_WIDTH - 300, 70 + i * 25))
        
        # FPS显示
        fps_text = self.font.render(f"FPS: {self.fps}", True, COLORS['yellow'])
        self.screen.blit(fps_text, (SCREEN_WIDTH - 150, 20))
        
        # 调试信息
        if self.show_debug:
            debug_text = self.small_font.render("调试模式: 开启 (按D关闭)", True, COLORS['cyan'])
            self.screen.blit(debug_text, (20, SCREEN_HEIGHT - 40))
            
            # 物理参数
            params = [
                f"重力: {self.mario.physics.gravity}",
                f"跳跃力: {self.mario.physics.jump_force}",
                f"行走速度: {self.mario.physics.walk_speed}",
                f"奔跑速度: {self.mario.physics.run_speed}"
            ]
            
            for i, param in enumerate(params):
                param_text = self.small_font.render(param, True, COLORS['cyan'])
                self.screen.blit(param_text, (SCREEN_WIDTH - 300, SCREEN_HEIGHT - 100 + i * 25))
    
    def draw_debug_overlay(self):
        """绘制调试覆盖层"""
        if not self.show_debug:
            return
        
        # 马里奥碰撞框
        debug_color = COLORS['cyan']
        mario_rect = pygame.Rect(
            int(self.mario.position.x),
            int(self.mario.position.y),
            self.mario.width,
            self.mario.height
        )
        pygame.draw.rect(self.screen, debug_color, mario_rect, 2)
        
        # 速度向量
        vector_scale = 0.1
        start_x = self.mario.position.x + self.mario.width // 2
        start_y = self.mario.position.y + self.mario.height // 2
        end_x = start_x + self.mario.velocity.x * vector_scale
        end_y = start_y + self.mario.velocity.y * vector_scale
        
        pygame.draw.line(self.screen, COLORS['red'], 
                        (start_x, start_y), (end_x, end_y), 3)
        
        # 向量箭头
        if self.mario.velocity.length() > 10:
            angle = math.atan2(self.mario.velocity.y, self.mario.velocity.x)
            arrow_length = 10
            arrow_angle = math.pi / 6  # 30度
            
            # 左箭头翼
            left_x = end_x - arrow_length * math.cos(angle + arrow_angle)
            left_y = end_y - arrow_length * math.sin(angle + arrow_angle)
            
            # 右箭头翼
            right_x = end_x - arrow_length * math.cos(angle - arrow_angle)
            right_y = end_y - arrow_length * math.sin(angle - arrow_angle)
            
            pygame.draw.line(self.screen, COLORS['red'], (end_x, end_y), (left_x, left_y), 2)
            pygame.draw.line(self.screen, COLORS['red'], (end_x, end_y), (right_x, right_y), 2)
        
        # 地面线
        pygame.draw.line(self.screen, COLORS['yellow'],
                        (0, self.mario.ground_level),
                        (SCREEN_WIDTH, self.mario.ground_level), 1)
        
        # 坐标网格（每100像素）
        grid_color = (100, 100, 100, 100)
        for x in range(0, SCREEN_WIDTH, 100):
            pygame.draw.line(self.screen, grid_color, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 100):
            pygame.draw.line(self.screen, grid_color, (0, y), (SCREEN_WIDTH, y), 1)
    
    def draw(self):
        """绘制所有内容"""
        # 绘制背景
        self.draw_background()
        
        # 绘制环境
        self.draw_environment()
        
        # 绘制马里奥
        self.mario.draw(self.screen)
        
        # 绘制调试覆盖层
        self.draw_debug_overlay()
        
        # 绘制UI
        self.draw_ui()
        
        # 更新显示
        pygame.display.flip()
    
    def run(self):
        """运行演示"""
        print("=" * 60)
        print("超级玛丽：像素复兴 - 2D渲染演示")
        print("=" * 60)
        print("使用箭头键或WASD控制马里奥")
        print("Shift + 方向键: 奔跑")
        print("空格: 跳跃 (可二段跳)")
        print("S: 蹲下")
        print("R: 重置位置")
        print("D: 切换调试信息")
        print("ESC: 退出")
        print("=" * 60)
        
        last_time = time.time()
        
        while self.running:
            # 计算delta time
            current_time = time.time()
            delta_time = current_time - last_time
            last_time = current_time
            
            # 限制delta time，防止卡顿
            if delta_time > 0.1:
                delta_time = 1.0 / FPS
            
            # 处理事件
            self.handle_events()
            
            # 更新游戏状态
            self.update(delta_time)
            
            # 绘制
            self.draw()
            
            # 控制帧率
            self.clock.tick(FPS)
        
        # 退出
        pygame.quit()
        print("\n演示结束!")
        print("下一步: 实现完整的游戏引擎和物理系统")

def main():
    """主函数"""
    demo = Simple2DRenderDemo()
    demo.run()

if __name__ == "__main__":
    main()
