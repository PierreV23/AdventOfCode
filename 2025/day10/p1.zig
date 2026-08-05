const util = @import("util");
const std = @import("std");

const print = @import("std").debug.print;

fn parseButton(allocator: std.mem.Allocator, button_string: []const u8) ![]u64 {
    var nrs = try util.split(allocator, button_string[1 .. button_string.len - 1], ","[0..]);
    defer nrs.deinit(allocator);

    var switches = try allocator.alloc(u64, nrs.items.len);
    // defer allocator.free(switches);
    for (nrs.items, 0..) |nr_str, idx| {
        switches[idx] = try util.parseIntDec(u64, nr_str);
    }

    return switches;
}

pub fn parseState(allocator: std.mem.Allocator, string: []const u8) ![]bool {
    var state = try allocator.alloc(bool, string.len);
    for (0..string.len) |idx| {
        state[idx] = string[idx] == '#';
    }
    return state;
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

    var tot: u64 = 0;

    for (lines) |line| {
        var split = try util.split(allocator, line, " "[0..]);
        defer split.deinit(allocator);

        const goal_str = split.items[0][1 .. split.items[0].len - 1];
        const goal = try parseState(allocator, goal_str);
        defer allocator.free(goal);

        var buttons = try allocator.alloc([]u64, split.items.len - 2);
        defer {
            for (buttons) |button| allocator.free(button);
            allocator.free(buttons);
        }
        for (1..split.items.len - 1) |idx| {
            buttons[idx - 1] = try parseButton(allocator, split.items[idx]);
        }

        print("{any} {any}\n", .{ goal, buttons });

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

        tot += break_sol: {
            while (combination_size <= buttons.len) : (combination_size += 1) {
                var iter = CombIterator.init(buttons.len, combination_size, &indices);
                while (iter.next()) {
                    var state = try allocator.alloc(bool, goal.len);
                    defer allocator.free(state);
                    @memset(state, false);

                    for (indices[0..combination_size]) |button_idx| {
                        for (buttons[button_idx]) |idx| {
                            state[idx] = state[idx] != true;
                        }
                    }

                    var all = true;
                    for (state, goal) |s, g| {
                        if (s != g) {
                            all = false;
                            break;
                        }
                    }

                    if (all) {
                        print("Found solution with {} buttons: ", .{combination_size});
                        for (indices[0..combination_size]) |button_idx| {
                            print("{} ", .{button_idx});
                        }
                        print("\n", .{});
                        break :break_sol combination_size;
                    }
                }
            }

            break :break_sol 0;
        };
    }

    print("{}\n", .{tot});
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
