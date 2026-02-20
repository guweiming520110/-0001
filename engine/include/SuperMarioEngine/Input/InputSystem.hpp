#pragma once

#include <memory>
#include <string>
#include <unordered_map>
#include <functional>
#include <vector>
#include <glm/glm.hpp>

namespace SuperMarioEngine {

// 键盘按键枚举（兼容GLFW键码）
enum class Key {
    Unknown = -1,
    
    // 字母键
    A = 65, B, C, D, E, F, G, H, I, J, K, L, M,
    N, O, P, Q, R, S, T, U, V, W, X, Y, Z,
    
    // 数字键
    Num0 = 48, Num1, Num2, Num3, Num4,
    Num5, Num6, Num7, Num8, Num9,
    
    // 功能键
    Escape = 256,
    Enter = 257,
    Tab = 258,
    Backspace = 259,
    Insert = 260,
    Delete = 261,
    Right = 262,
    Left = 263,
    Down = 264,
    Up = 265,
    PageUp = 266,
    PageDown = 267,
    Home = 268,
    End = 269,
    CapsLock = 280,
    ScrollLock = 281,
    NumLock = 282,
    PrintScreen = 283,
    Pause = 284,
    
    // F键
    F1 = 290, F2, F3, F4, F5, F6,
    F7, F8, F9, F10, F11, F12,
    F13, F14, F15, F16, F17, F18,
    F19, F20, F21, F22, F23, F24, F25,
    
    // 小键盘
    KP0 = 320, KP1, KP2, KP3, KP4,
    KP5, KP6, KP7, KP8, KP9,
    KPDecimal = 330,
    KPDivide = 331,
    KPMultiply = 332,
    KPSubtract = 333,
    KPAdd = 334,
    KPEnter = 335,
    KPEqual = 336,
    
    // 修饰键
    LeftShift = 340,
    LeftControl = 341,
    LeftAlt = 342,
    LeftSuper = 343,
    RightShift = 344,
    RightControl = 345,
    RightAlt = 346,
    RightSuper = 347,
    Menu = 348,
    
    // 其他键
    Space = 32,
    Apostrophe = 39,
    Comma = 44,
    Minus = 45,
    Period = 46,
    Slash = 47,
    Semicolon = 59,
    Equal = 61,
    LeftBracket = 91,
    Backslash = 92,
    RightBracket = 93,
    GraveAccent = 96,
    World1 = 161,
    World2 = 162
};

// 鼠标按钮枚举
enum class MouseButton {
    Left = 0,
    Right = 1,
    Middle = 2,
    Button4 = 3,
    Button5 = 4,
    Button6 = 5,
    Button7 = 6,
    Button8 = 7
};

// 游戏手柄按钮枚举
enum class GamepadButton {
    A = 0,
    B = 1,
    X = 2,
    Y = 3,
    LeftBumper = 4,
    RightBumper = 5,
    Back = 6,
    Start = 7,
    Guide = 8,
    LeftThumb = 9,
    RightThumb = 10,
    DPadUp = 11,
    DPadRight = 12,
    DPadDown = 13,
    DPadLeft = 14,
    
    // PlayStation样式
    Cross = A,
    Circle = B,
    Square = X,
    Triangle = Y
};

// 游戏手柄轴枚举
enum class GamepadAxis {
    LeftX = 0,
    LeftY = 1,
    RightX = 2,
    RightY = 3,
    LeftTrigger = 4,
    RightTrigger = 5
};

// 输入动作状态
enum class InputActionState {
    Released = 0,    // 按键释放
    Pressed = 1,     // 按键按下（当前帧）
    Down = 2,        // 按键按住
    Repeated = 3     // 按键重复（用于文本输入）
};

// 输入动作类型
enum class InputActionType {
    Button,     // 按钮动作（按下/释放）
    Axis,       // 轴动作（-1.0到1.0）
    Vector2,    // 2D向量动作
    Trigger     // 触发器动作（0.0到1.0）
};

// 输入动作绑定
struct InputActionBinding {
    std::string name;                    // 动作名称
    InputActionType type;                // 动作类型
    
    // 按钮绑定
    std::vector<Key> keyboardButtons;    // 键盘按键
    std::vector<MouseButton> mouseButtons; // 鼠标按钮
    std::vector<GamepadButton> gamepadButtons; // 手柄按钮
    
    // 轴绑定
    std::vector<GamepadAxis> gamepadAxes; // 手柄轴
    
    // 灵敏度
    float sensitivity = 1.0f;            // 灵敏度乘数
    float deadzone = 0.1f;               // 死区（轴动作）
    bool invert = false;                 // 是否反转
    
    // 组合键
    std::vector<Key> modifiers;          // 修饰键（Shift, Ctrl, Alt等）
    
    // 手柄ID（-1表示任何手柄）
    int gamepadId = -1;
};

// 输入动作值
struct InputActionValue {
    InputActionType type;
    union {
        float axisValue;                 // 用于Axis和Trigger类型
        glm::vec2 vectorValue;          // 用于Vector2类型
        struct {
            InputActionState state;      // 用于Button类型
            bool wasPressed;             // 是否刚刚按下
            bool wasReleased;            // 是否刚刚释放
        } button;
    };
    
    InputActionValue() : type(InputActionType::Button) {
        button.state = InputActionState::Released;
        button.wasPressed = false;
        button.wasReleased = false;
    }
};

// 输入事件回调
using KeyCallback = std::function<void(Key key, InputActionState state, int mods)>;
using MouseButtonCallback = std::function<void(MouseButton button, InputActionState state, int mods)>;
using MouseMoveCallback = std::function<void(double x, double y)>;
using MouseScrollCallback = std::function<void(double xoffset, double yoffset)>;
using GamepadCallback = std::function<void(int gamepadId, bool connected)>;
using TextInputCallback = std::function<void(unsigned int codepoint)>;

/**
 * @brief 输入系统
 * 
 * 负责处理所有输入设备（键盘、鼠标、游戏手柄）的输入，
 * 并提供动作映射和事件系统。
 */
class InputSystem {
public:
    virtual ~InputSystem() = default;
    
    /**
     * @brief 初始化输入系统
     * @param window 窗口句柄（平台相关）
     * @return 初始化是否成功
     */
    virtual bool Initialize(void* window = nullptr) = 0;
    
    /**
     * @brief 更新输入状态（每帧调用）
     */
    virtual void Update() = 0;
    
    /**
     * @brief 关闭输入系统
     */
    virtual void Shutdown() = 0;
    
    // 键盘输入
    /**
     * @brief 检查按键是否按下
     * @param key 按键
     * @return 是否按下
     */
    virtual bool IsKeyDown(Key key) const = 0;
    
    /**
     * @brief 检查按键是否刚刚按下（当前帧）
     * @param key 按键
     * @return 是否刚刚按下
     */
    virtual bool IsKeyPressed(Key key) const = 0;
    
    /**
     * @brief 检查按键是否刚刚释放（当前帧）
     * @param key 按键
     * @return 是否刚刚释放
     */
    virtual bool IsKeyReleased(Key key) const = 0;
    
    /**
     * @brief 获取按键重复状态
     * @param key 按键
     * @return 是否重复
     */
    virtual bool IsKeyRepeated(Key key) const = 0;
    
    // 鼠标输入
    /**
     * @brief 获取鼠标位置（窗口坐标）
     * @return 鼠标位置
     */
    virtual glm::vec2 GetMousePosition() const = 0;
    
    /**
     * @brief 获取鼠标移动增量
     * @return 鼠标移动增量
     */
    virtual glm::vec2 GetMouseDelta() const = 0;
    
    /**
     * @brief 获取鼠标滚轮偏移
     * @return 鼠标滚轮偏移
     */
    virtual glm::vec2 GetMouseScroll() const = 0;
    
    /**
     * @brief 检查鼠标按钮是否按下
     * @param button 鼠标按钮
     * @return 是否按下
     */
    virtual bool IsMouseButtonDown(MouseButton button) const = 0;
    
    /**
     * @brief 检查鼠标按钮是否刚刚按下
     * @param button 鼠标按钮
     * @return 是否刚刚按下
     */
    virtual bool IsMouseButtonPressed(MouseButton button) const = 0;
    
    /**
     * @brief 检查鼠标按钮是否刚刚释放
     * @param button 鼠标按钮
     * @return 是否刚刚释放
     */
    virtual bool IsMouseButtonReleased(MouseButton button) const = 0;
    
    /**
     * @brief 设置鼠标位置
     * @param position 新位置
     */
    virtual void SetMousePosition(const glm::vec2& position) = 0;
    
    /**
     * @brief 设置鼠标光标可见性
     * @param visible 是否可见
     */
    virtual void SetMouseCursorVisible(bool visible) = 0;
    
    /**
     * @brief 设置鼠标光标模式
     * @param mode 模式（0=正常，1=隐藏，2=禁用）
     */
    virtual void SetMouseCursorMode(int mode) = 0;
    
    // 游戏手柄输入
    /**
     * @brief 检查游戏手柄是否连接
     * @param gamepadId 手柄ID（0-15）
     * @return 是否连接
     */
    virtual bool IsGamepadConnected(int gamepadId) const = 0;
    
    /**
     * @brief 获取游戏手柄名称
     * @param gamepadId 手柄ID
     * @return 手柄名称
     */
    virtual std::string GetGamepadName(int gamepadId) const = 0;
    
    /**
     * @brief 检查游戏手柄按钮是否按下
     * @param gamepadId 手柄ID
     * @param button 按钮
     * @return 是否按下
     */
    virtual bool IsGamepadButtonDown(int gamepadId, GamepadButton button) const = 0;
    
    /**
     * @brief 检查游戏手柄按钮是否刚刚按下
     * @param gamepadId 手柄ID
     * @param button 按钮
     * @return 是否刚刚按下
     */
    virtual bool IsGamepadButtonPressed(int gamepadId, GamepadButton button) const = 0;
    
    /**
     * @brief 检查游戏手柄按钮是否刚刚释放
     * @param gamepadId 手柄ID
     * @param button 按钮
     * @return 是否刚刚释放
     */
    virtual bool IsGamepadButtonReleased(int gamepadId, GamepadButton button) const = 0;
    
    /**
     * @brief 获取游戏手柄轴值
     * @param gamepadId 手柄ID
     * @param axis 轴
     * @return 轴值（-1.0到1.0）
     */
    virtual float GetGamepadAxis(int gamepadId, GamepadAxis axis) const = 0;
    
    /**
     * @brief 获取游戏手柄触发器值
     * @param gamepadId 手柄ID
     * @param trigger 触发器（LeftTrigger或RightTrigger）
     * @return 触发器值（0.0到1.0）
     */
    virtual float GetGamepadTrigger(int gamepadId, GamepadAxis trigger) const = 0;
    
    // 输入动作系统
    /**
     * @brief 注册输入动作
     * @param binding 动作绑定
     * @return 是否成功
     */
    virtual bool RegisterAction(const InputActionBinding& binding) = 0;
    
    /**
     * @brief 取消注册输入动作
     * @param actionName 动作名称
     */
    virtual void UnregisterAction(const std::string& actionName) = 0;
    
    /**
     * @brief 获取输入动作值
     * @param actionName 动作名称
     * @return 动作值
     */
    virtual InputActionValue GetActionValue(const std::string& actionName) const = 0;
    
    /**
     * @brief 检查输入动作是否激活
     * @param actionName 动作名称
     * @return 是否激活
     */
    virtual bool IsActionActive(const std::string& actionName) const = 0;
    
    /**
     * @brief 检查输入动作是否刚刚激活
     * @param actionName 动作名称
     * @return 是否刚刚激活
     */
    virtual bool IsActionPressed(const std::string& actionName) const = 0;
    
    /**
     * @brief 检查输入动作是否刚刚释放
     * @param actionName 动作名称
     * @return 是否刚刚释放
     */
    virtual bool IsActionReleased(const std::string& actionName) const = 0;
    
    /**
     * @brief 获取输入动作的轴值
     * @param actionName 动作名称
     * @return 轴值
     */
    virtual float GetActionAxis(const std::string& actionName) const = 0;
    
    /**
     * @brief 获取输入动作的2D向量值
     * @param actionName 动作名称
     * @return 2D向量值
     */
    virtual glm::vec2 GetActionVector2(const std::string& actionName) const = 0;
    
    // 事件回调
    /**
     * @brief 设置键盘事件回调
     * @param callback 回调函数
     */
    virtual void SetKeyCallback(const KeyCallback& callback) = 0;
    
    /**
     * @brief 设置鼠标按钮事件回调
     * @param callback 回调函数
     */
    virtual void SetMouseButtonCallback(const MouseButtonCallback& callback) = 0;
    
    /**
     * @brief 设置鼠标移动事件回调
     * @param callback 回调函数
     */
    virtual void SetMouseMoveCallback(const MouseMoveCallback& callback) = 0;
    
    /**
     * @brief 设置鼠标滚轮事件回调
     * @param callback 回调函数
     */
    virtual void SetMouseScrollCallback(const MouseScrollCallback& callback) = 0;
    
    /**
     * @brief 设置游戏手柄事件回调
     * @param callback 回调函数
     */
    virtual void SetGamepadCallback(const GamepadCallback& callback) = 0;
    
    /**
     * @brief 设置文本输入事件回调
     * @param callback 回调函数
     */
    virtual void SetTextInputCallback(const TextInputCallback& callback) = 0;
    
    // 输入上下文
    /**
     * @brief 创建输入上下文
     * @param contextName 上下文名称
     */
    virtual void CreateContext(const std::string& contextName) = 0;
    
    /**
     * @brief 激活输入上下文
     * @param contextName 上下文名称
     */
    virtual void ActivateContext(const std::string& contextName) = 0;
    
    /**
     * @brief 停用输入上下文
     * @param contextName 上下文名称
     */
    virtual void DeactivateContext(const std::string& contextName) = 0;
    
    /**
     * @brief 删除输入上下文
     * @param contextName 上下文名称
     */
    virtual void DeleteContext(const std::string& contextName) = 0;
    
    // 振动反馈（游戏手柄）
    /**
     * @brief 设置游戏手柄振动
     * @param gamepadId 手柄ID
     * @param leftMotor 左马达强度（0.0-1.0）
     * @param rightMotor 右马达强度（0.0-1.0）
     * @param duration 持续时间（毫秒，0表示持续）
     */
    virtual void SetGamepadVibration(int gamepadId, float leftMotor, float rightMotor, int duration = 0) = 0;
    
    /**
     * @brief 停止游戏手柄振动
     * @param gamepadId 手柄ID
     */
    virtual void StopGamepadVibration(int gamepadId) = 0;
    
    // 输入录制和回放
    /**
     * @brief 开始录制输入
     * @param filename 文件名
     * @return 是否成功
     */
    virtual bool StartRecording(const std::string& filename) = 0;
    
    /**
     * @brief 停止录制输入
     */
    virtual void StopRecording() = 0;
    
    /**
     * @brief 开始回放输入
     * @param filename 文件名
     * @return 是否成功
     */
    virtual bool StartPlayback(const std::string& filename) = 0;
    
    /**
     * @brief 停止回放输入
     */
    virtual void StopPlayback() = 0;
    
    /**
     * @brief 检查是否正在录制
     */
    virtual bool IsRecording() const = 0;
    
    /**
     * @brief 检查是否正在回放
     */
    virtual bool IsPlayingBack() const = 0;
};

/**
 *