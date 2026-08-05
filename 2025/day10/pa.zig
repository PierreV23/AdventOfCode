const std = @import("std");

pub fn main() void {
    const data = [_]usize{ 1, 2, 3 }; // your actual data

    var indices: [3]usize = undefined; // separate buffer for combination indices

    var combination_size: usize = 1;
    while (combination_size <= data.len) : (combination_size += 1) {
        var iter = CombIterator.init(data.len, combination_size, &indices);
        while (iter.next()) {
            // Your logic here - indices[0..size] are the indexes into data
            for (indices[0..combination_size]) |idx| {
                std.debug.print("{} ", .{data[idx]});
            }
            std.debug.print("\n", .{});
            // Can break here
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
