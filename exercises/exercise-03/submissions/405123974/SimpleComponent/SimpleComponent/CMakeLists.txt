cmake_minimum_required(VERSION 3.20)

project(SimpleComponent LANGUAGES CXX)

# Create the DLL
add_library(MathLibrary SHARED
    MathLibrary/MathComponent.cpp
)

# Define DLL export macro
target_compile_definitions(MathLibrary
    PRIVATE MATHCOMPONENT_EXPORTS
)

# Include directory
target_include_directories(MathLibrary
    PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/MathLibrary
)

# Create the main application
add_executable(MathApp
    MathApp/main.cpp
)

# Link the DLL
target_link_libraries(MathApp
    PRIVATE MathLibrary
)

# Copy DLL next to the executable
add_custom_command(TARGET MathApp POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
    $<TARGET_FILE:MathLibrary>
    $<TARGET_FILE_DIR:MathApp>
)