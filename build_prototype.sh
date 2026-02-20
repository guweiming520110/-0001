#!/bin/bash

# 超级玛丽游戏原型构建脚本
# 用法: ./build_prototype.sh [clean|run|test]

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$PROJECT_ROOT/build"
PROTOTYPE_EXE="$BUILD_DIR/mario_prototype"

echo "=== 超级玛丽游戏原型构建系统 ==="
echo "项目根目录: $PROJECT_ROOT"
echo "构建目录: $BUILD_DIR"

# 检查依赖
check_dependencies() {
    echo "检查系统依赖..."
    
    # 检查C++编译器
    if command -v g++ &> /dev/null; then
        echo "✓ 找到 g++: $(g++ --version | head -1)"
    elif command -v clang++ &> /dev/null; then
        echo "✓ 找到 clang++: $(clang++ --version | head -1)"
    else
        echo "✗ 错误: 未找到C++编译器 (g++ 或 clang++)"
        exit 1
    fi
    
    # 检查CMake
    if command -v cmake &> /dev/null; then
        echo "✓ 找到 CMake: $(cmake --version | head -1)"
    else
        echo "✗ 错误: 未找到 CMake"
        exit 1
    fi
    
    # 检查Make
    if command -v make &> /dev/null; then
        echo "✓ 找到 Make: $(make --version | head -1)"
    else
        echo "✗ 错误: 未找到 Make"
        exit 1
    fi
    
    echo "所有依赖检查通过 ✓"
}

# 清理构建目录
clean_build() {
    echo "清理构建目录..."
    if [ -d "$BUILD_DIR" ]; then
        rm -rf "$BUILD_DIR"
        echo "构建目录已清理"
    else
        echo "构建目录不存在，无需清理"
    fi
}

# 配置项目
configure_project() {
    echo "配置项目..."
    mkdir -p "$BUILD_DIR"
    cd "$BUILD_DIR"
    
    # 选择编译器
    if command -v g++ &> /dev/null; then
        COMPILER="g++"
    else
        COMPILER="clang++"
    fi
    
    cmake "$PROJECT_ROOT" \
        -DCMAKE_CXX_COMPILER="$COMPILER" \
        -DCMAKE_BUILD_TYPE=Debug \
        -DBUILD_PROTOTYPE=ON
    
    echo "项目配置完成 ✓"
}

# 构建项目
build_project() {
    echo "构建项目..."
    cd "$BUILD_DIR"
    
    # 获取CPU核心数
    if command -v nproc &> /dev/null; then
        CORES=$(nproc)
    else
        CORES=4
    fi
    
    echo "使用 $CORES 个核心进行编译..."
    make -j$CORES
    
    if [ -f "$PROTOTYPE_EXE" ]; then
        echo "构建成功! 可执行文件: $PROTOTYPE_EXE"
    else
        echo "✗ 错误: 构建失败，未生成可执行文件"
        exit 1
    fi
}

# 运行原型
run_prototype() {
    echo "运行马里奥移动原型..."
    
    if [ ! -f "$PROTOTYPE_EXE" ]; then
        echo "可执行文件不存在，正在构建..."
        build_project
    fi
    
    echo "=== 启动原型 ==="
    "$PROTOTYPE_EXE"
}

# 运行测试
run_tests() {
    echo "运行测试..."
    
    if [ ! -d "$BUILD_DIR" ]; then
        echo "构建目录不存在，正在配置和构建..."
        configure_project
        build_project
    fi
    
    cd "$BUILD_DIR"
    
    if [ -f "CTestTestfile.cmake" ]; then
        ctest --output-on-failure
    else
        echo "未找到测试配置"
    fi
}

# 创建简单CMakeLists.txt（如果不存在）
create_simple_cmake() {
    if [ ! -f "$PROJECT_ROOT/CMakeLists.txt" ]; then
        echo "创建简单的 CMakeLists.txt..."
        cat > "$PROJECT_ROOT/CMakeLists.txt" << 'EOF'
cmake_minimum_required(VERSION 3.15)
project(SuperMarioPrototype VERSION 1.0.0 LANGUAGES CXX)

# 设置C++标准
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# 输出目录
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)

# 编译器选项
if(MSVC)
    add_compile_options(/W4 /WX /EHsc)
else()
    add_compile_options(-Wall -Wextra -Werror -pedantic)
endif()

# 原型可执行文件
add_executable(mario_prototype
    game/src/MarioPrototype.cpp
)

# 安装目标
install(TARGETS mario_prototype DESTINATION bin)
EOF
        echo "CMakeLists.txt 创建完成"
    fi
}

# 主函数
main() {
    case "${1:-build}" in
        "clean")
            clean_build
            ;;
        "configure")
            check_dependencies
            create_simple_cmake
            configure_project
            ;;
        "build")
            check_dependencies
            create_simple_cmake
            if [ ! -d "$BUILD_DIR" ]; then
                configure_project
            fi
            build_project
            ;;
        "run")
            run_prototype
            ;;
        "test")
            run_tests
            ;;
        "all")
            check_dependencies
            create_simple_cmake
            clean_build
            configure_project
            build_project
            run_tests
            ;;
        "help"|"-h"|"--help")
            echo "用法: $0 [command]"
            echo ""
            echo "命令:"
            echo "  clean     清理构建目录"
            echo "  configure 配置项目"
            echo "  build     构建项目（默认）"
            echo "  run       运行原型"
            echo "  test      运行测试"
            echo "  all       执行所有步骤（清理、配置、构建、测试）"
            echo "  help      显示此帮助信息"
            ;;
        *)
            echo "未知命令: $1"
            echo "使用 '$0 help' 查看可用命令"
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"