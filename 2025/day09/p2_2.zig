const util = @import("util");
const std = @import("std");

const print = std.debug.print;

const Point = util.PointXY;
const HorizontalLine = util.HorizontalLine;
const VerticalLine = util.VerticalLine;
const Line = util.Line;

fn edgePassesThroughRect(min_x: u64, max_x: u64, min_y: u64, max_y: u64, horizontal_lines: []const HorizontalLine, vertical_lines: []const VerticalLine) bool {
    for (horizontal_lines) |hl| if ((hl.y > min_y and hl.y < max_y) and (hl.x_max > min_x and hl.x_min < max_x)) return true;
    for (vertical_lines) |vl| if ((vl.x > min_x and vl.x < max_x) and (vl.y_max > min_y and vl.y_min < max_y)) return true;
    return false;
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

    var horizontal_lines: std.ArrayList(HorizontalLine) = .empty;
    defer horizontal_lines.deinit(allocator);
    var vertical_lines: std.ArrayList(VerticalLine) = .empty;
    defer vertical_lines.deinit(allocator);

    var prev_point = tiles.items[tiles.items.len - 1];
    for (tiles.items) |curr_point| {
        const line = util.getLine(prev_point, curr_point);
        switch (line) {
            .HorizontalLine => |h| try horizontal_lines.append(allocator, h),
            .VerticalLine => |v| try vertical_lines.append(allocator, v),
        }
        prev_point = curr_point;
    }

    var max_val: u64 = 0;
    var two_points: [2]Point = undefined;

    for (tiles.items, 0..) |point1, i| for (tiles.items[i + 1 ..]) |point2| {
        if (point1.x == point2.x or point1.y == point2.y) continue;

        const min_x = @min(point1.x, point2.x);
        const max_x = @max(point1.x, point2.x);
        const min_y = @min(point1.y, point2.y);
        const max_y = @max(point1.y, point2.y);

        if (edgePassesThroughRect(min_x, max_x, min_y, max_y, horizontal_lines.items, vertical_lines.items)) {
            continue;
        }

        const area = (max_x - min_x + 1) * (max_y - min_y + 1);
        if (area > max_val) {
            max_val = area;
            two_points = .{ point1, point2 };
        }
    };

    print("{} {any}\n", .{ max_val, two_points });
}
