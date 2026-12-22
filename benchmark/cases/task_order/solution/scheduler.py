def order(dependencies):
    """Return tasks so that each one comes after everything it depends on.

    dependencies maps a task to the tasks it needs. A task that appears only as
    a requirement is included too. Ready tasks are ordered alphabetically.
    Raises ValueError if there is a cycle.
    """
    remaining = {task: set(needs) for task, needs in dependencies.items()}
    for needs in dependencies.values():
        for task in needs:
            remaining.setdefault(task, set())
    result = []
    while remaining:
        ready = sorted(task for task, needs in remaining.items() if not needs)
        if not ready:
            raise ValueError("dependency cycle")
        task = ready[0]
        result.append(task)
        del remaining[task]
        for needs in remaining.values():
            needs.discard(task)
    return result
