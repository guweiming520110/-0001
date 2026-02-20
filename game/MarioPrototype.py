#!/usr/bin/env python3
"""
超级玛丽移动原型 - Python版本
用于快速原型测试和验证
"""

import math
import time
import sys
import os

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

class MarioState:
    """马里奥状态枚举"""
    IDLE = "站立"
    WALKING = "行走"
    RUNNING = "奔跑"
    JUMPING = "跳跃"
    FALLING = "下落"
    CROUCHING = "蹲下"
    SLIDING = "滑铲"
    DEAD = "死亡"

class MarioDirection:
    """马里奥方向枚举"""
    RIGHT = "右"
    LEFT = "左"

class MarioPhysics:
    """马里奥物理参数"""
    def __init__(self):
        self.walk_speed = 3.0
        self.run_speed = 6.0
        self.jump_force = 10.0
        self.gravity = 20.0
        self.max_fall_speed = 15.0
        self.acceleration = 15.0
        self.deceleration = 20.0
        self.air_control = 0.5
        self.friction = 8.0

class Mario:
    """马里奥角色类"""
    def __init__(self):
        self.position = Vec2(0.0, 0.0)
        self.velocity = Vec2(0.0, 0.0)
        self.state = MarioState.IDLE
        self.direction = MarioDirection.RIGHT
        self.physics = MarioPhysics()
        
        self.is_on_ground = True
        self.jump_pressed = False
        self.can_double_jump = True
        self.target_velocity_x = 0.0
        
        # 动画状态
        self.animation_frame = 0
        self.animation_timer = 0.0
        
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
        
        # 简单地面检测（原型中假设y=0是地面）
        if self.position.y >= 0.0:
            self.position.y = 0.0
            self.is_on_ground = True
            self.can_double_jump = True
            
            # 如果在地面上且没有垂直速度，切换到站立状态
            if abs(self.velocity.x) < 0.1 and self.state == MarioState.FALLING:
                self.state = MarioState.IDLE
        else:
            self.is_on_ground = False
            
            # 更新空中状态
            if self.velocity.y > 0.0:
                self.state = MarioState.JUMPING
            else:
                self.state = MarioState.FALLING
        
        # 更新方向
        if self.velocity.x > 0.1:
            self.direction = MarioDirection.RIGHT
        elif self.velocity.x < -0.1:
            self.direction = MarioDirection.LEFT
        
        # 重置跳跃状态
        self.jump_pressed = False
        
        # 更新动画
        self._update_animation(delta_time)
    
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
            self.state = MarioState.JUMPING
            self.jump_pressed = True
            print("💨 马里奥跳跃！")
        elif self.can_double_jump and not self.jump_pressed:
            self.velocity.y = -self.physics.jump_force * 0.8  # 二段跳弱一些
            self.can_double_jump = False
            self.state = MarioState.JUMPING
            self.jump_pressed = True
            print("✨ 马里奥二段跳！")
        else:
            print("⚠️  无法跳跃")
    
    def crouch(self, crouching):
        """蹲下"""
        if crouching and self.is_on_ground:
            self.state = MarioState.CROUCHING
            self.velocity.x *= 0.5  # 蹲下时减速
        elif self.state == MarioState.CROUCHING:
            self.state = MarioState.IDLE
    
    def get_ascii_art(self):
        """获取ASCII艺术表示"""
        if self.state == MarioState.JUMPING:
            return "🦸‍♂️💨"  # 跳跃的马里奥
        elif self.state == MarioState.CROUCHING:
            return "🧎‍♂️"    # 蹲下的马里奥
        elif self.state == MarioState.RUNNING:
            return "🏃‍♂️💨"   # 奔跑的马里奥
        elif self.state == MarioState.WALKING:
            return "🚶‍♂️"    # 行走的马里奥
        elif self.state == MarioState.FALLING:
            return "🦸‍♂️⬇️"   # 下落的马里奥
        else:
            return "🦸‍♂️"     # 站立的马里奥
    
    def print_status(self):
        """打印状态信息"""
        print("\n" + "="*50)
        print("超级玛丽移动原型 - 状态报告")
        print("="*50)
        print(f"位置: {self.position}")
        print(f"速度: {self.velocity}")
        print(f"状态: {self.state}")
        print(f"方向: {self.direction}")
        print(f"在地面: {'是' if self.is_on_ground else '否'}")
        print(f"可二段跳: {'是' if self.can_double_jump else '否'}")
        print(f"目标水平速度: {self.target_velocity_x:.2f}")
        print("="*50)
    
    def _update_horizontal_movement(self, delta_time):
        """更新水平移动"""
        current_accel = self.physics.acceleration if self.is_on_ground else self.physics.acceleration * self.physics.air_control
        current_decel = self.physics.deceleration if self.is_on_ground else self.physics.deceleration * self.physics.air_control
        
        # 向目标速度加速
        if abs(self.target_velocity_x - self.velocity.x) > 0.1:
            accel = current_accel if self.target_velocity_x > self.velocity.x else -current_accel
            self.velocity.x += accel * delta_time
            
            # 防止过冲
            if (accel > 0 and self.velocity.x > self.target_velocity_x) or \
               (accel < 0 and self.velocity.x < self.target_velocity_x):
                self.velocity.x = self.target_velocity_x
        else:
            # 减速到停止
            if abs(self.velocity.x) > 0.1:
                decel = -current_decel if self.velocity.x > 0 else current_decel
                self.velocity.x += decel * delta_time
                
                # 防止振荡
                if (decel < 0 and self.velocity.x < 0) or (decel > 0 and self.velocity.x > 0):
                    self.velocity.x = 0.0
            else:
                self.velocity.x = 0.0
        
        # 地面摩擦
        if self.is_on_ground and abs(self.target_velocity_x) < 0.1:
            self.velocity.x *= (1.0 - self.physics.friction * delta_time)
            if abs(self.velocity.x) < 0.1:
                self.velocity.x = 0.0
        
        # 更新状态
        if self.is_on_ground:
            if abs(self.velocity.x) < 0.1:
                self.state = MarioState.IDLE
            elif abs(self.velocity.x) < self.physics.walk_speed * 0.7:
                self.state = MarioState.WALKING
            else:
                self.state = MarioState.RUNNING
    
    def _update_animation(self, delta_time):
        """更新动画"""
        self.animation_timer += delta_time
        
        # 简单的动画帧更新（每0.1秒更新一帧）
        if self.animation_timer >= 0.1:
            self.animation_timer = 0.0
            self.animation_frame = (self.animation_frame + 1) % 4

class MarioPrototype:
    """马里奥原型测试类"""
    def __init__(self):
        self.mario = Mario()
        self.running = True
        self.delta_time = 0.016  # 假设60FPS
        self.last_time = time.time()
        
    def print_controls(self):
        """打印控制说明"""
        print("\n" + "═"*60)
        print("            🎮 超级玛丽移动原型测试 🎮")
        print("═"*60)
        print("控制说明:")
        print("  A / D      - 左右移动")
        print("  Shift+A/D  - 奔跑 (输入 A+ 或 D+)")
        print("  空格       - 跳跃/二段跳")
        print("  S          - 蹲下")
        print("  P          - 打印状态")
        print("  C          - 清除屏幕")
        print("  Q          - 退出")
        print("═"*60)
        print("提示: 按Enter键更新游戏状态")
        print("═"*60 + "\n")
    
    def clear_screen(self):
        """清除屏幕"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def process_input(self, input_str):
        """处理用户输入"""
        if not input_str:
            return True
        
        cmd = input_str[0].lower()
        shift_pressed = len(input_str) > 1 and input_str[1] == '+'
        
        if cmd == 'a':
            if shift_pressed:
                self.mario.move_left(running=True)
                print("←← 马里奥向左奔跑！")
            else:
                self.mario.move_left(running=False)
                print("← 马里奥向左行走")
        elif cmd == 'd':
            if shift_pressed:
                self.mario.move_right(running=True)
                print("→→ 马里奥向右奔跑！")
            else:
                self.mario.move_right(running=False)
                print("→ 马里奥向右行走")
        elif cmd == ' ':
            self.mario.jump()
        elif cmd == 's':
            self.mario.crouch(True)
            print("↓ 马里奥蹲下")
        elif cmd == 'p':
            self.mario.print_status()
        elif cmd == 'c':
            self.clear_screen()
            self.print_controls()
        elif cmd == 'q':
            print("\n感谢测试！游戏开发继续... 🚀")
            self.running = False
        else:
            print(f"未知命令: {input_str}")
        
        # 自动释放蹲下
        if cmd == 's':
            self.mario.crouch(False)
        
        # 自动停止移动（如果没有持续按键）
        if cmd not in ['a', 'd']:
            self.mario.stop_moving()
        
        return self.running
    
    def update_game(self):
        """更新游戏状态"""
        current_time = time.time()
        self.delta_time = current_time - self.last_time
        self.last_time = current_time
        
        # 限制delta_time，防止卡顿
        if self.delta_time > 0.1:
            self.delta_time = 0.016
        
        self.mario.update(self.delta_time)
    
    def display_game(self):
        """显示游戏状态"""
        # 简单的图形显示
        mario_art = self.mario.get_ascii_art()
        direction_arrow = "→" if self.mario.direction == MarioDirection.RIGHT else "←"
        
        print(f"\n[{mario_art}] 马里奥 {direction_arrow}")
        print(f"位置: X={self.mario.position.x:7.2f}, Y={self.mario.position.y:7.2f}")
        print(f"速度: X={self.mario.velocity.x:7.2f}, Y={self.mario.velocity.y:7.2f}")
        print(f"状态: {self.mario.state:10s} | FPS: {int(1/self.delta_time) if self.delta_time > 0 else 0}")
        print("-" * 50)
    
    def run(self):
        """运行原型测试"""
        self.clear_screen()
        self.print_controls()
        
        try:
            while self.running:
                # 显示游戏状态
                self.display_game()
                
                # 获取用户输入
                try:
                    user_input = input("输入命令 > ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\n\n退出原型测试")
                    break
                
                # 处理输入
                if not self.process_input(user_input):
                    break
                
                # 更新游戏状态
                self.update_game()
                
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            import traceback
            traceback.print_exc()

def main():
    """主函数"""
    print("启动超级玛丽游戏开发项目...")
    print("项目: 超级玛丽：像素复兴")
    print("版本: 原型测试 v1.0")
    print("日期: 2026年2月20日")
    print("\n" + "🌟" * 30 + "\n")
    
    prototype = MarioPrototype()
    prototype.run()
    
    print("\n" + "✅" * 30)
    print("原型测试完成！")
    print("下一步: 实现2D渲染系统和物理引擎")
    print("✅" * 30)

if __name__ == "__main__":
    main()