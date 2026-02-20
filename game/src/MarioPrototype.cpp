#include <iostream>
#include <memory>
#include <cmath>

// 简单控制台原型 - 马里奥移动系统

namespace MarioPrototype {

// 向量2D结构
struct Vec2 {
    float x, y;
    
    Vec2(float x = 0.0f, float y = 0.0f) : x(x), y(y) {}
    
    Vec2 operator+(const Vec2& other) const {
        return Vec2(x + other.x, y + other.y);
    }
    
    Vec2 operator-(const Vec2& other) const {
        return Vec2(x - other.x, y - other.y);
    }
    
    Vec2 operator*(float scalar) const {
        return Vec2(x * scalar, y * scalar);
    }
    
    float Length() const {
        return std::sqrt(x * x + y * y);
    }
    
    Vec2 Normalized() const {
        float len = Length();
        if (len > 0.0f) {
            return Vec2(x / len, y / len);
        }
        return Vec2(0.0f, 0.0f);
    }
};

// 马里奥状态
enum class MarioState {
    Idle,
    Walking,
    Running,
    Jumping,
    Falling,
    Crouching,
    Sliding,
    Dead
};

// 马里奥方向
enum class MarioDirection {
    Right,
    Left
};

// 马里奥物理参数
struct MarioPhysics {
    float walkSpeed = 3.0f;
    float runSpeed = 6.0f;
    float jumpForce = 10.0f;
    float gravity = 20.0f;
    float maxFallSpeed = 15.0f;
    float acceleration = 15.0f;
    float deceleration = 20.0f;
    float airControl = 0.5f;
    float friction = 8.0f;
};

// 马里奥类
class Mario {
public:
    Mario() : position(0.0f, 0.0f), velocity(0.0f, 0.0f), state(MarioState::Idle), 
              direction(MarioDirection::Right), isOnGround(false), 
              jumpPressed(false), canDoubleJump(true) {}
    
    void Update(float deltaTime) {
        // 应用重力
        if (!isOnGround) {
            velocity.y += physics.gravity * deltaTime;
            if (velocity.y > physics.maxFallSpeed) {
                velocity.y = physics.maxFallSpeed;
            }
        } else {
            velocity.y = 0.0f;
        }
        
        // 水平移动
        UpdateHorizontalMovement(deltaTime);
        
        // 更新位置
        position = position + velocity * deltaTime;
        
        // 简单地面检测（原型中假设y=0是地面）
        if (position.y >= 0.0f) {
            position.y = 0.0f;
            isOnGround = true;
            canDoubleJump = true;
            
            // 如果在地面上且没有垂直速度，切换到站立状态
            if (std::abs(velocity.x) < 0.1f && state == MarioState::Falling) {
                state = MarioState::Idle;
            }
        } else {
            isOnGround = false;
            
            // 更新空中状态
            if (velocity.y > 0.0f) {
                state = MarioState::Jumping;
            } else {
                state = MarioState::Falling;
            }
        }
        
        // 更新方向
        if (velocity.x > 0.1f) {
            direction = MarioDirection::Right;
        } else if (velocity.x < -0.1f) {
            direction = MarioDirection::Left;
        }
        
        // 重置跳跃状态
        jumpPressed = false;
    }
    
    void MoveLeft(bool running = false) {
        float targetSpeed = running ? -physics.runSpeed : -physics.walkSpeed;
        targetVelocityX = targetSpeed;
    }
    
    void MoveRight(bool running = false) {
        float targetSpeed = running ? physics.runSpeed : physics.walkSpeed;
        targetVelocityX = targetSpeed;
    }
    
    void StopMoving() {
        targetVelocityX = 0.0f;
    }
    
    void Jump() {
        if (isOnGround) {
            velocity.y = -physics.jumpForce;
            isOnGround = false;
            state = MarioState::Jumping;
            jumpPressed = true;
        } else if (canDoubleJump && !jumpPressed) {
            velocity.y = -physics.jumpForce * 0.8f; // 二段跳弱一些
            canDoubleJump = false;
            state = MarioState::Jumping;
            jumpPressed = true;
        }
    }
    
    void Crouch(bool crouching) {
        if (crouching && isOnGround) {
            state = MarioState::Crouching;
            velocity.x *= 0.5f; // 蹲下时减速
        } else if (state == MarioState::Crouching) {
            state = MarioState::Idle;
        }
    }
    
    // 获取信息
    Vec2 GetPosition() const { return position; }
    Vec2 GetVelocity() const { return velocity; }
    MarioState GetState() const { return state; }
    MarioDirection GetDirection() const { return direction; }
    bool IsOnGround() const { return isOnGround; }
    
    void PrintStatus() const {
        std::cout << "马里奥状态:\n";
        std::cout << "  位置: (" << position.x << ", " << position.y << ")\n";
        std::cout << "  速度: (" << velocity.x << ", " << velocity.y << ")\n";
        std::cout << "  状态: ";
        switch (state) {
            case MarioState::Idle: std::cout << "站立"; break;
            case MarioState::Walking: std::cout << "行走"; break;
            case MarioState::Running: std::cout << "奔跑"; break;
            case MarioState::Jumping: std::cout << "跳跃"; break;
            case MarioState::Falling: std::cout << "下落"; break;
            case MarioState::Crouching: std::cout << "蹲下"; break;
            case MarioState::Sliding: std::cout << "滑铲"; break;
            case MarioState::Dead: std::cout << "死亡"; break;
        }
        std::cout << "\n";
        std::cout << "  方向: " << (direction == MarioDirection::Right ? "右" : "左") << "\n";
        std::cout << "  在地面: " << (isOnGround ? "是" : "否") << "\n";
        std::cout << "  可二段跳: " << (canDoubleJump ? "是" : "否") << "\n";
    }

private:
    void UpdateHorizontalMovement(float deltaTime) {
        float currentAccel = isOnGround ? physics.acceleration : physics.acceleration * physics.airControl;
        float currentDecel = isOnGround ? physics.deceleration : physics.deceleration * physics.airControl;
        
        // 向目标速度加速
        if (std::abs(targetVelocityX - velocity.x) > 0.1f) {
            float accel = (targetVelocityX > velocity.x) ? currentAccel : -currentAccel;
            velocity.x += accel * deltaTime;
            
            // 防止过冲
            if ((accel > 0 && velocity.x > targetVelocityX) || 
                (accel < 0 && velocity.x < targetVelocityX)) {
                velocity.x = targetVelocityX;
            }
        } else {
            // 减速到停止
            if (std::abs(velocity.x) > 0.1f) {
                float decel = (velocity.x > 0) ? -currentDecel : currentDecel;
                velocity.x += decel * deltaTime;
                
                // 防止振荡
                if ((decel < 0 && velocity.x < 0) || (decel > 0 && velocity.x > 0)) {
                    velocity.x = 0.0f;
                }
            } else {
                velocity.x = 0.0f;
            }
        }
        
        // 地面摩擦
        if (isOnGround && std::abs(targetVelocityX) < 0.1f) {
            velocity.x *= (1.0f - physics.friction * deltaTime);
            if (std::abs(velocity.x) < 0.1f) {
                velocity.x = 0.0f;
            }
        }
        
        // 更新状态
        if (isOnGround) {
            if (std::abs(velocity.x) < 0.1f) {
                state = MarioState::Idle;
            } else if (std::abs(velocity.x) < physics.walkSpeed * 0.7f) {
                state = MarioState::Walking;
            } else {
                state = MarioState::Running;
            }
        }
    }
    
    Vec2 position;
    Vec2 velocity;
    MarioState state;
    MarioDirection direction;
    MarioPhysics physics;
    
    bool isOnGround;
    bool jumpPressed;
    bool canDoubleJump;
    float targetVelocityX = 0.0f;
};

// 简单控制台测试
void RunConsolePrototype() {
    std::cout << "=== 超级玛丽移动原型测试 ===\n";
    std::cout << "控制说明:\n";
    std::cout << "  A/D - 左右移动\n";
    std::cout << "  Shift+A/D - 奔跑\n";
    std::cout << "  空格 - 跳跃/二段跳\n";
    std::cout << "  S - 蹲下\n";
    std::cout << "  Q - 退出\n";
    std::cout << "  P - 打印状态\n";
    std::cout << "===========================\n\n";
    
    Mario mario;
    bool running = true;
    float deltaTime = 0.016f; // 假设60FPS
    
    while (running) {
        std::cout << "> ";
        std::string input;
        std::getline(std::cin, input);
        
        if (input.empty()) {
            mario.Update(deltaTime);
            continue;
        }
        
        char cmd = input[0];
        bool shiftPressed = input.length() > 1 && input[1] == '+';
        
        switch (cmd) {
            case 'a':
            case 'A':
                if (shiftPressed) {
                    mario.MoveLeft(true); // 奔跑
                } else {
                    mario.MoveLeft(false); // 行走
                }
                break;
                
            case 'd':
            case 'D':
                if (shiftPressed) {
                    mario.MoveRight(true); // 奔跑
                } else {
                    mario.MoveRight(false); // 行走
                }
                break;
                
            case ' ':
                mario.Jump();
                break;
                
            case 's':
            case 'S':
                mario.Crouch(true);
                break;
                
            case 'p':
            case 'P':
                mario.PrintStatus();
                break;
                
            case 'q':
            case 'Q':
                running = false;
                std::cout << "退出原型测试\n";
                break;
                
            default:
                std::cout << "未知命令\n";
                break;
        }
        
        // 更新马里奥状态
        mario.Update(deltaTime);
        
        // 自动释放蹲下
        if (cmd == 's' || cmd == 'S') {
            mario.Crouch(false);
        }
        
        // 自动停止移动（如果没有持续按键）
        if (cmd == 'a' || cmd == 'A' || cmd == 'd' || cmd == 'D') {
            // 在实际游戏中，这会由输入系统处理
        } else {
            mario.StopMoving();
        }
    }
}

} // namespace MarioPrototype

int main() {
    MarioPrototype::RunConsolePrototype();
    return 0;
}