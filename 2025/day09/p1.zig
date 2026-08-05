const util = @import("util");
const std = @import("std");

const print = @import("std").debug.print;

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

    const Point = struct { x: u64, y: u64 };
    var tiles: std.ArrayList(Point) = .empty;
    defer tiles.deinit(allocator);

    for (lines) |line| {
        var s = try util.split(allocator, line, ",");
        defer s.deinit(allocator);
        const point: Point = .{
            .x = try util.parseIntDec(u64, s.items[0]),
            .y = try util.parseIntDec(u64, s.items[1]),
        };
        try tiles.append(allocator, point);
    }

    var max_val: u64 = 0;
    var two_points: [2]Point = undefined;

    for (tiles.items, 0..) |point1, i| for (tiles.items, 0..) |point2, j| if (i > j) {
        const diff_x = (if (point1.x > point2.x) point1.x - point2.x else point2.x - point1.x) + 1;
        const diff_y = (if (point1.y > point2.y) point1.y - point2.y else point2.y - point1.y) + 1;
        const size = diff_x * diff_y;
        if (size > max_val) {
            max_val = size;
            two_points = .{ point1, point2 };
        }
    };

    print("{} {any}\n", .{ max_val, two_points });
}
