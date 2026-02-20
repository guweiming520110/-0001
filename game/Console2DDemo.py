#!/usr/bin/env python3
"""
控制台2D演示 - 使用字符图形显示马里奥移动
不需要外部依赖
"""

import os
import sys
import time
import math
import threading
import select

# 控制台尺寸
CONSOLE_WIDTH = 80
CONSOLE_HEIGHT = 24

# 字符图形
CHARS = {
    'mario': [' 🦸‍♂️ ', ' 🏃‍♂️ ', ' 🧎‍♂️ ', ' 🦸‍♂️💨 '],
    'ground': '▓',
    'brick': '▒',
    'cloud': '☁',
    'pipe': '█',
    'question': '？',
    'sky': ' ',
    'grass': '░',
    'mountain': '▲'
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
    
    def length(self):
        return math.sqrt(self.x * self.x + self.y * self.y)

class MarioPhysics:
    """马里奥物理参数（控制台版本）"""
    def __init__(self):
        self.walk_speed = 30.0  # 字符/秒
        self.run_speed = 50.0   # 字符/秒
        self.jump_force = 60.0  # 字符/秒
        self.gravity = 150.0    # 字符/秒²
        self.max_fall_speed = 80.0  # 字符/秒
        self.acceleration = 200.0   # 字符/秒²
        self.deceleration = 250.0   # 字符/秒²
        self.air_control = 0.5
        self.friction = 10.0

class Mario:
    """马里奥角色类（控制台版本）"""
    def __init__(self):
        self.position = Vec2(CONSOLE_WIDTH // 2, CONSOLE_HEIGHT - 5)
        self.velocity = Vec2(0.0, 0.0)
        self.physics = MarioPhysics()
        
        self.is_on_ground = True
        self.jump_pressed = False
        self.can_double_jump = True
        self.target_velocity_x = 0.0
        
        # 动画状态
        self.animation_frame = 0
        self.direction = 1  # 1=右, -1=左
        self.is_running = False
        self.is_jumping = False
        self.is_crouching = False
        
        # 地面高度
        self.ground_level = CONSOLE_HEIGHT - 3
    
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
        if self.position.y >= self.ground_level:
            self.position.y = self.ground_level
            self.is_on_ground = True
            self.can_double_jump = True
            self.is_jumping = False
        else:
            self.is_on_ground = False
            self.is_jumping = self.velocity.y < 0
        
        # 更新方向
        if self.velocity.x > 1.0:
            self.direction = 1
            self.is_running = abs(self.velocity.x) > self.physics.walk_speed * 0.7
        elif self.velocity.x < -1.0:
            self.direction = -1
            self.is_running = abs(self.velocity.x) > self.physics.walk_speed * 0.7
        else:
            self.is_running = False
        
        # 重置跳跃状态
        self.jump_pressed = False
        
        # 更新动画
        self._update_animation(delta_time)
        
        # 屏幕边界检查
        if self.position.x < 1:
            self.position.x = 1
            self.velocity.x = 0
        elif self.position.x > CONSOLE_WIDTH - 2:
            self.position.x = CONSOLE_WIDTH - 2
            self.velocity.x = 0
    
    def _update_horizontal_movement(self, delta_time):
        """更新水平移动"""
        current_accel = self.physics.acceleration if self.is_on_ground else self.physics.acceleration * self.physics.air_control
        current_decel = self.physics.deceleration if self.is_on_ground else self.physics.deceleration * self.physics.air_control
        
        # 向目标速度加速
        if abs(self.target_velocity_x - self.velocity.x) > 1.0:
            accel = current_accel if self.target_velocity_x > self.velocity.x else -current_accel
            self.velocity.x += accel * delta_time
            
            # 防止过冲
            if (accel > 0 and self.velocity.x > self.target_velocity_x) or \
               (accel < 0 and self.velocity.x < self.target_velocity_x):
                self.velocity.x = self.target_velocity_x
        else:
            # 减速到停止
            if abs(self.velocity.x) > 1.0:
                decel = -current_decel if self.velocity.x > 0 else current_decel
                self.velocity.x += decel * delta_time
                
                # 防止振荡
                if (decel < 0 and self.velocity.x < 0) or (decel > 0 and self.velocity.x > 0):
                    self.velocity.x = 0.0
            else:
                self.velocity.x = 0.0
        
        # 地面摩擦
        if self.is_on_ground and abs(self.target_velocity_x) < 1.0:
            self.velocity.x *= (1.0 - self.physics.friction * delta_time)
            if abs(self.velocity.x) < 1.0:
                self.velocity.x = 0.0
    
    def _update_animation(self, delta_time):
        """更新动画"""
        # 简单的动画帧更新
        if self.is_on_ground and abs(self.velocity.x) > 5.0:
            self.animation_frame = (self.animation_frame + 1) % 2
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
    
    def get_char(self):
        """获取当前字符表示"""
        if self.is_jumping:
            return CHARS['mario'][3]  # 跳跃
        elif self.is_crouching:
            return CHARS['mario'][2]  # 蹲下
        elif self.is_running or self.animation_frame > 0:
            return CHARS['mario'][1]  # 奔跑
        else:
            return CHARS['mario'][0]  # 站立

class Console2DDemo:
    """控制台2D演示"""
    def __init__(self):
        self.mario = Mario()
        self.running = True
        self.last_time = time.time()
        self.frame_count = 0
        self.fps = 0
        self.last_fps_time = time.time()
        
        # 输入线程
        self.input_thread = None
        self.input_buffer = []
        self.input_lock = threading.Lock()
        
        # 游戏世界
        self.ground_level = CONSOLE_HEIGHT - 3
        self.bricks = []
        self.clouds = []
        
        self._init_world()
    
    def _init_world(self):
        """初始化游戏世界"""
        # 砖块
        for i in range(5):
            self.bricks.append({
                'x': 10 + i * 8,
                'y': self.ground_level - 2
            })
        
        # 问号砖块
        self.question_blocks = [
            {'x': 30, 'y': self.ground_level - 4, 'active': True},
            {'x': 40, 'y': self.ground_level - 4, 'active': True}
        ]
        
        # 云朵
        self.clouds = [
            {'x': 5, 'y': 3, 'speed': 0.5},
            {'x': 25, 'y': 5, 'speed': 0.7},
            {'x': 50, 'y': 4, 'speed': 0.6}
        ]
    
    def start_input_thread(self):
        """启动输入线程"""
        def input_worker():
            while self.running:
                # 非阻塞读取输入
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    try:
                        ch = sys.stdin.read(1)
                        with self.input_lock:
                            self.input_buffer.append(ch)
                    except:
                        break
        
        self.input_thread = threading.Thread(target=input_worker, daemon=True)
        self.input_thread.start()
    
    def get_input(self):
        """获取输入"""
        with self.input_lock:
            if self.input_buffer:
                return self.input_buffer.pop(0)
        return None
    
    def clear_screen(self):
        """清屏"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def draw_frame(self):
        """绘制一帧"""
        # 创建帧缓冲区
        frame = [[' ' for _ in range(CONSOLE_WIDTH)] for _ in range(CONSOLE_HEIGHT)]
        
        # 绘制天空
        for y in range(self.ground_level):
            for x in range(CONSOLE_WIDTH):
                frame[y][x] = CHARS['sky']
        
        # 绘制云朵
        for cloud in self.clouds:
            x = int(cloud['x'])
            y = int(cloud['y'])
            if 0 <= x < CONSOLE_WIDTH and 0 <= y < CONSOLE_HEIGHT:
                frame[y][x] = CHARS['cloud']
        
        # 绘制山脉
        for x in range(CONSOLE_WIDTH):
            mountain_height = int(3 * math.sin(x / 10) + 2)
            for y in range(mountain_height):
                draw_y = self.ground_level - y - 1
                if 0 <= draw_y < CONSOLE_HEIGHT:
                    frame[draw_y][x] = CHARS['mountain']
        
        # 绘制地面
        for x in range(CONSOLE_WIDTH):
            frame[self.ground_level][x] = CHARS['ground']
            frame[self.ground_level + 1][x] = CHARS['grass']
        
        # 绘制砖块
        for brick in self.bricks:
            x = int(brick['x'])
            y = int(brick['y'])
            if 0 <= x < CONSOLE_WIDTH and 0 <= y < CONSOLE_HEIGHT:
                frame[y][x] = CHARS['brick']
        
        # 绘制问号砖块
        for block in self.question_blocks:
            x = int(block['x'])
            y = int(block['y'])
            if 0 <= x < CONSOLE_WIDTH and 0 <= y < CONSOLE_HEIGHT:
                frame[y][x] = CHARS['question'] if block['active'] else CHARS['brick']
        
        # 绘制管道
        pipe_x = 60
        pipe_height = 4
        for y in range(pipe_height):
            draw_y = self.ground_level - y
            if 0 <= draw_y < CONSOLE_HEIGHT:
                frame[draw_y][pipe_x] = CHARS['pipe']
                frame[draw_y][pipe_x + 1] = CHARS['pipe']
        
        # 绘制马里奥
        mario_x = int(self.mario.position.x)
        mario_y = int(self.mario.position.y)
        mario_char = self.mario.get_char()
        
        # 确保马里奥在屏幕内
        if 0 <= mario_x < CONSOLE_WIDTH and 0 <= mario_y < CONSOLE_HEIGHT:
            # 处理多字符表情
            char_len = len(mario_char)
            for i in range(char_len):
                pos_x = mario_x + i
                if 0 <= pos_x < CONSOLE_WIDTH:
                    frame[mario_y][pos_x] = mario_char[i]
        
        # 转换为字符串
        frame_lines = []
        for y in range(CONSOLE_HEIGHT):
            frame_lines.append(''.join(frame[y]))
        
        return frame_lines
    
    def draw_ui(self, frame_lines):
        """绘制UI"""
        # 状态信息
        status = [
            "=" * CONSOLE_WIDTH,
            "超级玛丽：像素复兴 - 控制台2D演示",
            "=" * CONSOLE_WIDTH,
            f"位置: ({self.mario.position.x:.1f}, {self.mario.position.y:.1f})",
            f"速度: ({self.mario.velocity.x:.1f}, {self.mario.velocity.y:.1f})",
            f"状态: {'地面' if self.mario.is_on_ground else '空中'} | "
            f"方向: {'右' if self.mario.direction == 1 else '左'} | "
            f"动作: {'奔跑' if self.mario.is_running else '行走' if abs(self.mario.velocity.x) > 1 else '站立'}",
            f"跳跃: {'是' if self.mario.is_jumping else '否'} | "
            f"蹲下: {'是' if self.mario.is_crouching else '否'} | "
            f"二段跳: {'可用' if self.mario.can_double_jump else '已用'}",
            f"FPS: {self.fps}",
            "-" * CONSOLE_WIDTH,
            "控制: [A]左 [D]右 [Shift+A/D]奔跑 [空格]跳跃 [S]蹲下 [R]重置 [Q]退出",
            "=" * CONSOLE_WIDTH
        ]
        
        # 合并到帧
        full_output = []
        full_output.extend(frame_lines)
        full_output.extend(status)
        
        return '\n'.join(full_output)
    
    def update_world(self, delta_time):
        """更新游戏世界"""
        # 更新云朵
        for cloud in self.clouds:
            cloud['x'] += cloud['speed'] * delta_time
            if cloud['x'] > CONSOLE_WIDTH:
                cloud['x'] = -5
    
    def handle_input(self):
        """处理输入"""
        ch = self.get_input()
        if not ch:
            return
        
        ch_lower = ch.lower()
        
        if ch_lower == 'q':
            self.running = False
        elif ch_lower == 'r':
            # 重置马里奥
            self.mario = Mario()
        elif ch_lower == 's':
            self.mario.crouch(True)
        elif ch_lower == ' ':
            if self.mario.jump():
                print("\a", end='', flush=True)  # 蜂鸣声表示跳跃
        elif ch_lower == 'a':
            # 检查是否按了Shift
            self.mario.move_left(running=False)
        elif ch_lower == 'd':
            self.mario.move_right(running=False)
        else:
            # 可能是控制字符
            pass
        
        # 释放蹲下
        if ch_lower == 's':
            self.mario.crouch(False)
    
    def run(self):
        """运行演示"""
        print("=" * CONSOLE_WIDTH)
        print("超级玛丽：像素复兴 - 控制台2D演示")
        print("=" * CONSOLE_WIDTH)
        print("使用字符图形显示2D游戏场景")
        print("控制说明:")
        print("  A/D - 左右移动")
        print("  空格 - 跳跃/二段跳")
        print("  S - 蹲下")
        print("  R - 重置位置")
        print("  Q - 退出")
        print("=" * CONSOLE_WIDTH)
        print("按任意键开始...")
        
        # 等待开始
        try:
            import termios
            import tty
            
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        except:
            # 如果不支持tty，等待回车
            input()
        
        # 设置非阻塞输入
        try:
            import termios
            import tty
            
            fd = sys.stdin.fileno()
            self.old_settings = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        except:
            print("警告: 无法设置非阻塞输入，使用标准输入")
        
        # 启动输入线程
        self.start_input_thread()
        
        # 主循环
        self.last_time = time.time()
        
        try:
            while self.running:
                # 计算delta time
                current_time = time.time()
                delta_time = current_time - self.last_time
                self.last_time = current_time
                
                # 限制delta time
                if delta_time > 0.1:
                    delta_time = 1.0 / 30.0  # 30 FPS
                
                # 处理输入
                self.handle_input()
                
                # 更新马里奥
                self.mario.update(delta_time)
                
                # 更新世界
                self.update_world(delta_time)
                
                # 绘制
                self.clear_screen()
                frame = self.draw_frame()
                output = self.draw_ui(frame)
                print(output, end='', flush=True)
                
                # 更新FPS计数
                self.frame_count += 1
                current_time = time.time()
                if current_time - self.last_fps_time >= 1.0:
                    self.fps = self.frame_count
                    self.frame_count = 0
                    self.last_fps_time = current_time
                
                # 控制帧率
                time.sleep(1.0 / 30.0)  # 30 FPS
                
        except KeyboardInterrupt:
            print("\n\n被用户中断")
        finally:
            # 恢复终端设置
            try:
                import termios
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self.old_settings)
            except:
                pass
            
            self.running = False
            if self.input_thread:
                self.input_thread.join(timeout=0.1)
            
            print("\n" + "=" * CONSOLE_WIDTH)
            print("演示结束!")
            print("下一步: 实现完整的游戏引擎和物理系统")
            print("=" * CONSOLE_WIDTH)

def main():
    """主函数"""
    demo = Console2DDemo()
    demo.run()

if __name__ == "__main__":
    main()