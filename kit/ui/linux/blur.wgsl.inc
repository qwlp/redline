// The blur behind frosted boxes: a picture made smaller and larger again, each step reading
// between the pixels of the one before.
@group(0) @binding(0) var src: texture_2d<f32>;
@group(0) @binding(1) var samp: sampler;

struct Out { @builtin(position) pos: vec4<f32>, @location(0) uv: vec2<f32> }

@vertex
fn full_vs(@builtin(vertex_index) i: u32) -> Out {
    let p = vec2<f32>(f32((i << 1u) & 2u), f32(i & 2u));
    var o: Out;
    o.pos = vec4<f32>(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0);
    o.uv = p;
    return o;
}

fn at(uv: vec2<f32>) -> vec4<f32> { return textureSampleLevel(src, samp, uv, 0.0); }

@fragment
fn copy_fs(in: Out) -> @location(0) vec4<f32> { return at(in.uv); }

@fragment
fn down_fs(in: Out) -> @location(0) vec4<f32> {
    let h = 1.0 / vec2<f32>(textureDimensions(src));
    return (at(in.uv) * 4.0 + at(in.uv - h) + at(in.uv + h) + at(in.uv + vec2<f32>(h.x, -h.y)) + at(in.uv + vec2<f32>(-h.x, h.y))) / 8.0;
}

@fragment
fn up_fs(in: Out) -> @location(0) vec4<f32> {
    let h = 0.5 / vec2<f32>(textureDimensions(src));
    var c = at(in.uv + vec2<f32>(-h.x * 2.0, 0.0)) + at(in.uv + vec2<f32>(h.x * 2.0, 0.0));
    c += at(in.uv + vec2<f32>(0.0, h.y * 2.0)) + at(in.uv + vec2<f32>(0.0, -h.y * 2.0));
    c += (at(in.uv + h) + at(in.uv - h) + at(in.uv + vec2<f32>(h.x, -h.y)) + at(in.uv + vec2<f32>(-h.x, h.y))) * 2.0;
    return c / 12.0;
}
