#pragma once
#include <cstdint>
namespace TitanPolicy {
struct Request {
 uint64_t generation=0, id=0;
 uint16_t path[8]{};
 uint8_t len=0, priority=0;
};
struct Answer {
 uint64_t generation=0, id=0;
 uint16_t move[4]{},bonus[4]{};
 uint64_t gpuProcessUs=0;
};
}
