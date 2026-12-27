import uuid


def uid():
    return uuid.uuid4().hex


def party():
    return dict(
        version=1,
        items=[],
        library=[],
        grid=0,
        grid_width=1,
        cell=64,
        alpha=95,
        color="#ffffff",
        snap=False,
        fog=False,
        strokes=[],
        history=[],
        combat=[],
        turn=0,
        round=1,
        template="",
        camera=[0, 0, 1],
    )


def item(kind, name, x, y, w=64, h=64, **extra):
    return dict(
        id=uid(),
        kind=kind,
        name=name,
        x=x,
        y=y,
        w=w,
        h=h,
        angle=0,
        group="",
        lock=False,
        hidden=False,
        asset="",
        **extra,
    )


def shows_combat_stats(role: int) -> bool:
    return role in (0, 3)  # Hero, enemy


def actor(name, x, y, role=0):
    return item(
        "actor",
        name,
        x,
        y,
        role=role,
        hp=12,
        maximum=12,
        temp=0,
        ac=12,
        initiative=0,
        color=["#43b9ae", "#619ff0", "#d3ac68", "#e36467"][role],
        body=0,
        notes="",
        status="",
        sheet="",
    )
