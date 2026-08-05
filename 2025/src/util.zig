const std = @import("std");

pub fn readUntilBlank(allocator: std.mem.Allocator) ![]const u8 {
    const stdin = std.fs.File.stdin();
    var buf: [4096]u8 = undefined;
    var reader = stdin.reader(&buf);
    const r = &reader.interface;

    var result: std.ArrayList(u8) = .empty;
    errdefer result.deinit(allocator);

    var line_buf = std.Io.Writer.Allocating.init(allocator);
    defer line_buf.deinit();

    while (true) {
        _ = r.streamDelimiter(&line_buf.writer, '\n') catch |err| {
            if (err == error.EndOfStream) break;
            return err;
        };
        _ = r.toss(1);

        if (line_buf.written().len == 0) break;

        try result.appendSlice(allocator, line_buf.written());
        try result.append(allocator, '\n');
        line_buf.clearRetainingCapacity();
    }

    return result.toOwnedSlice(allocator);
}

pub fn readUntilEOF(allocator: std.mem.Allocator) ![]const u8 {
    const stdin = std.fs.File.stdin();

    const contents = try stdin.readToEndAlloc(allocator, std.math.maxInt(usize));
    return contents;
}

pub fn intIsEven(n: anytype) bool {
    return (n & 0b1) == 0;
}

pub fn maxIdx(slice: anytype) ?usize {
    const inner_type = @typeInfo(@TypeOf(slice)).pointer.child;
    var high: ?inner_type = null;
    var high_idx: ?usize = null;

    for (slice, 0..) |el, idx| {
        if (high) |some| {
            if (some < el) {
                high = el;
                high_idx = idx;
            }
        } else {
            high = el;
            high_idx = idx;
        }
    }

    return high_idx;
}

pub fn max(slice: anytype) ?@typeInfo(@TypeOf(slice)).pointer.child {
    const inner_type = @typeInfo(@TypeOf(slice)).pointer.child;
    var high: ?inner_type = null;

    for (slice) |el| {
        if (high) |some| {
            if (some < el) {
                high = el;
            }
        } else {
            high = el;
        }
    }

    return high;
}

pub fn getCoords8(row: anytype, col: @TypeOf(row)) [8][2]@TypeOf(row) {
    // zig fmt: off
    const deltas = [8][2]@TypeOf(row){
        .{-1, -1}, .{-1, 0}, .{-1, 1},
        .{0, -1},            .{0, 1},
        .{1, -1},  .{1, 0},  .{1, 1},
    };

    var coords: [8][2]@TypeOf(row) = undefined;
    inline for (deltas, 0..) |delta, i| {
        coords[i] = .{ row + delta[0], col + delta[1] };
    }
    return coords;
}

pub fn getCoords4(row: anytype, col: @TypeOf(row)) [4][2]@TypeOf(row) {
    // zig fmt: off
    const deltas = [8][2]@TypeOf(row){
                   .{-1, 0},
        .{0, -1},            .{0, 1},
                   .{1, 0},
    };

    var coords: [8][2]@TypeOf(row) = undefined;
    inline for (deltas, 0..) |delta, i| {
        coords[i] = .{ row + delta[0], col + delta[1] };
    }
    return coords;
}


pub fn isWithinGrid(height: anytype, width: @TypeOf(height), row: @TypeOf(height), col: @TypeOf(height)) bool {
    return (0 <= row and row < height) and (0 <= col and col < width);
}


pub fn parseIntDec(comptime T: type, buf: []const u8) !T {
    return try std.fmt.parseInt(T, buf, 10);
}

pub fn withinIncl(left: anytype, right: @TypeOf(left), number: @TypeOf(left)) bool {
    return left <= number and number <= right;
}

pub fn overlapIncl(
    range1_left: anytype,
    range1_right: @TypeOf(range1_left),
    range2_left: @TypeOf(range1_left),
    range2_right: @TypeOf(range1_left),
) ?[2]@TypeOf(range1_left) {
    if (withinIncl(range1_left, range1_right, range2_left) or withinIncl(range1_left, range1_right, range2_right)) {
        return .{@min(range1_left, range2_left), @max(range1_right, range2_right)};
    }

    return null;
}



pub fn split(allocator: std.mem.Allocator, slice: anytype, delimiter: []const @typeInfo(@TypeOf(slice)).pointer.child) !std.ArrayList(@TypeOf(slice)) {
    const element_type = @typeInfo(@TypeOf(slice)).pointer.child;

    var seq: std.ArrayList(@TypeOf(slice)) = .empty;
    errdefer seq.deinit(allocator);

    if (delimiter.len == 1) {
        var it = std.mem.splitScalar(element_type, slice, delimiter[0]);
        while (it.next()) |el| {
            try seq.append(allocator, el);
        }
    } else {
        var it = std.mem.splitSequence(element_type, slice, delimiter);
        while (it.next()) |el| {
            try seq.append(allocator, el);
        }
    }

    return seq;
}

pub fn Point(comptime T: type) type {
    return struct {
        row: T,
        col: T
    };
}


// pub fn Set(comptime T: type) type {
//     return struct {
//         ahm: std.AutoHashMap(T, bool),
//         allocator: std.mem.Allocator,

//         const Self = @This();

//         pub fn init(allocator: std.mem.Allocator) Self {
//             const self: Self = .{
//                 .ahm = .init(allocator),
//                 .allocator = allocator
//             };
//             return self;
//         }

//         pub fn deinit(self: *Self) void {
//             self.ahm.deinit();
//         }

//         pub fn put(self: *Self, item: T) !void {
//             try self.ahm.put(item, true);
//         }

//         pub fn remove(self: *Self, item: T) bool {
//             return self.ahm.remove(item);
//         }

//         pub fn intersect(self: Self, other: Self) struct {
//             new: Self,
//             discarded: struct {
//                 ptrs: std.ArrayList(@typeInfo(T).pointer),
//                 allocator: std.mem.Allocator,

//                 pub fn deinit(self: @This()) void {
//                     self.ptrs.deinit(allocator);
//                 }
//             }
//         } {
//             var longer, var shorter = if (self.ahm.count() > other.ahm.count()) .{self, other} else .{other, self};
//             var shorter_cloned = shorter.ahm.(longer.allocator);

//         }
//     };
// }


pub const PointXY = struct { x: u64, y: u64 };

pub const LineType = enum {
    HorizontalLine,
    VerticalLine
};

pub const HorizontalLine = struct {
    y: u64,
    x_min: u64,
    x_max: u64,
};

pub const VerticalLine = struct {
    x: u64,
    y_min: u64,
    y_max: u64,
};

pub const Line = union(enum) {
    HorizontalLine: HorizontalLine,
    VerticalLine: VerticalLine,
};

pub fn lineKind(point1: PointXY, point2: PointXY) LineType {
    const same_x = point1.x == point2.x;
    const same_y = point1.y == point2.y;

    if (!same_x and same_y) return LineType.HorizontalLine;
    if (same_x and !same_y) return LineType.VerticalLine;
    unreachable;
}

pub fn getLine(point1: PointXY, point2: PointXY) Line {
    return switch (lineKind(point1, point2)) {
        .HorizontalLine => Line{ .HorizontalLine = .{.y = point1.y, .x_min = @min(point1.x, point2.x), .x_max = @max(point1.x, point2.x)}},
        .VerticalLine => Line{ .VerticalLine = .{ .x = point1.x, .y_min = @min(point1.y, point2.y), .y_max = @max(point1.y, point2.y)}}
    };
}

pub fn lineIntersect(vertical: VerticalLine, horizontal: HorizontalLine) bool {
    return (vertical.x > horizontal.x_min and
           vertical.x < horizontal.x_max and
           horizontal.y > vertical.y_min and
           horizontal.y < vertical.y_max) or (
               vertical.x > horizontal.x_min and
                  vertical.x < horizontal.x_max and
                  horizontal.y > vertical.y_min and
                  horizontal.y < vertical.y_max);
}
