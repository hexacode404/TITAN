// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <atomic>
#include <cstdint>
#include <mutex>
#include <string>

namespace X13 {
// Single UCI input writer. Readers only sample between iterations.
// A monotonically increasing token identifies a single go at one root.
inline std::mutex lock;
inline std::uint64_t current = 0, highWater = 0;
inline std::atomic<std::uint64_t> available{0};
inline std::string suggestion;
inline std::atomic<unsigned> accepted{0}, protectedSearches{0}, defenses{0};

inline void begin(std::uint64_t& id) {
    std::lock_guard<std::mutex> guard(lock);
    if (id <= highWater) id = 0;
    else highWater = id;
    current = id;
    available = 0;
    accepted = protectedSearches = defenses = 0;
}

inline void offer(std::uint64_t id, const std::string& move) {
    std::lock_guard<std::mutex> guard(lock);
    if (id && current == id && !available && (move.size() >= 9 && move.size() <= 11)) {
        suggestion = move;
        available.store(id, std::memory_order_release);
    }
}

inline std::string read(std::uint64_t id) {
    std::lock_guard<std::mutex> guard(lock);
    return id && current == id && available == id ? suggestion : "";
}
}
