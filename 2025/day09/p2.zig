const util = @import("util");
const std = @import("std");

const print = @import("std").debug.print;

const Point = util.PointXY;
const HorizontalLine = util.HorizontalLine;
const VerticalLine = util.VerticalLine;
const Line = util.Line;

pub fn pointOnEdge(point: Point, horizontal_lines: []const HorizontalLine, vertical_lines: []const VerticalLine) bool {
    for (horizontal_lines) |hl| {
        if (point.y == hl.y and point.x >= hl.x_min and point.x <= hl.x_max) return true;
    }
    for (vertical_lines) |vl| {
        if (point.x == vl.x and point.y >= vl.y_min and point.y <= vl.y_max) return true;
    }
    return false;
}

pub fn pointInLoop(point: Point, horizontal_lines: []const HorizontalLine, vertical_lines: []const VerticalLine) bool {
    // If point is on an edge, it's valid
    if (pointOnEdge(point, horizontal_lines, vertical_lines)) return true;

    // Cast a ray to the right from the point, count how many vertical edges it crosses
    var crossings: usize = 0;

    for (vertical_lines) |vl| {
        if (vl.x <= point.x) continue;
        if (point.y > vl.y_min and point.y < vl.y_max) {
            crossings += 1;
        }
    }

    return (crossings & 1) == 1;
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

    // print("tiles: {any}\n\nhort: {any}\n\nvert: {any}\n", .{ tiles.items, horizontal_lines.items, vertical_lines.items });

    var max_val: u64 = 0;
    var two_points: [2]Point = undefined;

    for (tiles.items, 0..) |point1, i| mainfor: for (tiles.items, 0..) |point2, j| if (i > j) {
        // print("Points: {any} {any}\n", .{ point1, point2 });
        if (point1.x == point2.x or point1.y == point2.y) {
            const edge = util.getLine(point1, point2);
            switch (edge) {
                .HorizontalLine => |he| {
                    for (vertical_lines.items) |vl| if (util.lineIntersect(vl, he)) continue :mainfor;
                },
                .VerticalLine => |ve| {
                    for (horizontal_lines.items) |hl| if (util.lineIntersect(ve, hl)) continue :mainfor;
                },
            }
            continue;
        } else {
            const point3 = Point{ .x = point1.x, .y = point2.y };
            const point4 = Point{ .x = point2.x, .y = point1.y };

            var reject = false;
            if (!pointInLoop(point3, horizontal_lines.items, vertical_lines.items)) {
                // print("Rejected {any} {any} because point3 {any} not in loop\n", .{ point1, point2, point3 });
                reject = true;
            }
            if (!pointInLoop(point4, horizontal_lines.items, vertical_lines.items)) {
                // print("Rejected {any} {any} because point4 {any} not in loop\n", .{ point1, point2, point4 });
                reject = true;
            }
            if (reject) continue :mainfor;

            const edge1 = util.getLine(point1, point3);
            const edge2 = util.getLine(point3, point2);
            const edge3 = util.getLine(point2, point4);
            const edge4 = util.getLine(point4, point1);

            const edges: [4]Line = .{ edge1, edge2, edge3, edge4 };

            var vertical_edges: [2]VerticalLine = undefined;
            var horizontal_edges: [2]HorizontalLine = undefined;
            var v_idx: usize = 0;
            var h_idx: usize = 0;

            for (edges) |edge| {
                switch (edge) {
                    .VerticalLine => |vl| {
                        vertical_edges[v_idx] = vl;
                        v_idx += 1;
                    },
                    .HorizontalLine => |hl| {
                        horizontal_edges[h_idx] = hl;
                        h_idx += 1;
                    },
                }
            }

            var reject_inner = false;
            for (horizontal_lines.items) |hl| for (vertical_edges) |ve| if (util.lineIntersect(ve, hl)) {
                // print("Rejected {any} {any} because ve {any} intersects hl {any}\n", .{ point1, point2, ve, hl });
                reject_inner = true;
            };
            for (vertical_lines.items) |vl| for (horizontal_edges) |he| if (util.lineIntersect(vl, he)) {
                // print("Rejected {any} {any} because vl {any} intersects he {any}\n", .{ point1, point2, vl, he });
                reject_inner = true;
            };

            if (reject_inner) continue :mainfor;
        }
        const diff_x = (if (point1.x > point2.x) point1.x - point2.x else point2.x - point1.x) + 1;
        const diff_y = (if (point1.y > point2.y) point1.y - point2.y else point2.y - point1.y) + 1;
        const size = diff_x * diff_y;
        // print("Passed: {any} {any} size={} max_val={}\n", .{ point1, point2, size, max_val });
        if (size > max_val) {
            max_val = size;
            two_points = .{ point1, point2 };
        }
    };

    print("{} {any}\n", .{ max_val, two_points });
}
