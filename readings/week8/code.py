vocabulary = 'I am Hamlet the prince of Denmark'.split()
goal = 'the prince am I'.split()

def all_stories_of_length(n, vocabulary):
    if n == 0:
        yield []
    else:
        for story in all_stories_of_length(n - 1, vocabulary):
            for word in vocabulary:
                yield story + [word]

for index, story in enumerate(all_stories_of_length(len(goal), vocabulary)):
    print(index, story)
    if story ==  goal:
        break


def mixtape(songs, target_duration):
    if target_duration < 0 or not songs:
        return None
    
    if target_duration == 0:
        return set()
    
    song = list(songs.keys())[0]
    songs_rest = {k: v for k, v in songs.items() if k != song}
    duration = songs[song]

    recursive_result1 = mixtape(songs_rest, target_duration - duration)
    if recursive_result1 is not None:
        return {song} | recursive_result1
    
    recursive_result2 = mixtape(songs_rest, target_duration)
    if recursive_result2 is not None:
        return recursive_result2
    
    return None


def mixtape_2(songs, target_duration):
    if target_duration == 0:
        return set()
    
    if not songs:
        return None
    
    for song, duration in songs.items():
        recursive_result = mixtape({k: v for k, v in songs.items() if k != song},
                                   target_duration - duration)
        if recursive_result is not None:
            return {song} | recursive_result
    return None


def mixtape_3(songs, target_duration, so_far = frozenset()):
    so_far_duration = sum(songs[s] for s in so_far)
    if so_far_duration == target_duration:
        return so_far
    
    if so_far_duration > target_duration:
        return None
    
    for song, duration in songs.items():
        if song in so_far:
            continue
        recursive_result = mixtape(songs, target_duration, so_far | {song})
        if recursive_result is not None:
            return recursive_result
    return None

def mixtape_4(songs, target_duration):
    agenda = [set()]
    
    while agenda:
        this_mixtape = agenda.pop()
        duration = sum(songs[s] for s in this_mixtape)
        if duration == target_duration:
            return this_mixtape
        if duration > target_duration:
            continue
        for song in songs:
            if song not in this_mixtape:
                agenda.append(this_mixtape | {song})
    return None


