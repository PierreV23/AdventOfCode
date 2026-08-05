const util = @import("util");
const std = @import("std");

const print = @import("std").debug.print;
const Int = u16;
fn parseButton(allocator: std.mem.Allocator, button_string: []const u8) ![]Int {
    var nrs = try util.split(allocator, button_string[1 .. button_string.len - 1], ","[0..]);
    defer nrs.deinit(allocator);

    var switches = try allocator.alloc(Int, nrs.items.len);
    // defer allocator.free(switches);
    for (nrs.items, 0..) |nr_str, idx| {
        switches[idx] = @intCast(@as(u16, @intCast(1)) << @as(u4, @intCast(try util.parseIntDec(Int, nr_str))));
    }

    return switches;
}

pub fn parseState(string: []const u8) Int {
    var int: Int = 0;
    for (0..string.len) |idx| {
        if (string[string.len - 1 - idx] == '#') int += @as(u16, @intCast(1)) << @as(u4, @intCast(idx));
    }
    return int;
}

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();

    const allocator = gpa.allocator();

    const text = try util.readUntilBlank(allocator);
    defer allocator.free(text);

    var lines_list = try util.split(allocator, text, "\n"[0..]);
    if (lines_list.items[lines_list.items.len - 1].len == 0) _ = lines_list.pop().?;
    const lines = try lines_list.toOwnedSlice(allocator);
    defer allocator.free(lines);

    var indices: [100]usize = undefined;

    for (lines) |line| {
        var split = try util.split(allocator, line, " "[0..]);
        defer split.deinit(allocator);

        const goal_str = split.items[0][1 .. split.items[0].len - 1];
        const goal = parseState(goal_str);
        const mask: Int = (@as(Int, 1) << @intCast(goal_str.len)) - 1;

        var buttons = try allocator.alloc([]Int, split.items.len - 3);
        defer {
            for (buttons) |button| allocator.free(button);
            allocator.free(buttons);
        }
        for (1..split.items.len - 2) |idx| {
            buttons[idx - 1] = try parseButton(allocator, split.items[idx]);
        }

        print("{b} {any}\n", .{ goal, buttons });

        // need mask of bits that has a bit that represent split.items[0][1 .. split.items[0].len - 1], so the same amount of bits as that length
        //
        // iterate through all combinations of buttons here,
        // then
        // 1. start with empy bits
        // 2. bit flip the buttons 1 by 1
        // 3. AND mask
        //
        //
        //
        // use a indices buffer of 100 (i checked input, this should be enough)
        //
        var combination_size: usize = 1;
        while (combination_size <= buttons.len) : (combination_size += 1) {
            var iter = CombIterator.init(buttons.len, combination_size, &indices);
            while (iter.next()) {
                var state: Int = 0;

                // Apply each button in the combination
                for (indices[0..combination_size]) |button_idx| {
                    for (buttons[button_idx]) |switch_bit| {
                        state ^= switch_bit; // XOR to flip bits
                    }
                }

                // Apply mask and check if we reached goal
                state &= mask;
                if (state == goal) {
                    print("Found solution with {} buttons: ", .{combination_size});
                    for (indices[0..combination_size]) |button_idx| {
                        print("{} ", .{button_idx});
                    }
                    print("\n", .{});
                    break;
                }
            }
        }
    }
}

const CombIterator = struct {
    length: usize,
    combination_size: usize,
    indices: []usize,
    first: bool,

    fn init(length: usize, combination_size: usize, indices: []usize) CombIterator {
        for (0..combination_size) |i| indices[i] = i;
        return .{ .length = length, .combination_size = combination_size, .indices = indices, .first = true };
    }

    fn next(self: *CombIterator) bool {
        if (self.first) {
            self.first = false;
            return true;
        }
        var i: isize = @intCast(self.combination_size - 1);
        while (i >= 0) : (i -= 1) {
            const ui: usize = @intCast(i);
            if (self.indices[ui] < self.length - self.combination_size + ui) {
                self.indices[ui] += 1;
                var j = ui + 1;
                while (j < self.combination_size) : (j += 1) {
                    self.indices[j] = self.indices[j - 1] + 1;
                }
                return true;
            }
        }
        return false;
    }
};
