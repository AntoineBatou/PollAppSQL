import random
import psycopg2
import database
from connection_pool import pool
from models.option import Option
from models.poll import Poll



MENU_PROMPT = """-- Menu --

1) Créer un nouveau sondage
2) Lister les sondages ouverts
3) Voter sur un sondage
4) Afficher les votes du sondage
5) Sélectionner un gagnant au hasard à partir d'une option du sondage
6) Quitter

Saisissez votre choix : """
NEW_OPTION_PROMPT = "Saisissez le texte de la nouvelle option (ou laissez-le vide pour ne plus ajouter d'options) : "


def prompt_create_poll():
    title = input("Saisir le titre du sondage : ")
    owner = input("Saisir le propriétaire du sondage : ")
    poll = Poll(title, owner)
    poll.save()

    while (new_option := input(NEW_OPTION_PROMPT)):
        poll.add_option(new_option)


def list_open_polls():
    for poll in Poll.all():
        print(f"{poll.id} : {poll.title} (créé par {poll.owner})")


def prompt_vote_poll():
    poll_id = int(input("Quel est le sondage sur lequel vous souhaitez voter ? "))

    _print_poll_options(Poll.get(poll_id).options)

    option_id = int(input("Saisissez l'option pour laquelle vous souhaitez voter : "))
    username = input("Saisissez le nom d'utilisateur sous lequel vous souhaitez voter : ")
    Option.get(option_id).vote(username)


def _print_poll_options(options):
    for option in options:
        print(f"{option.id}: {option.text}")


def show_poll_votes():
    poll_id = int(input("Saisissez le sondage pour lequel vous souhaitez voir les votes : "))
    poll = Poll.get(poll_id)
    options = poll.options
    votes_per_option = [len(option.votes) for option in options]
    total_votes = sum(votes_per_option)

    try:
        for option, votes in zip(options, votes_per_option):
            percentage = votes / total_votes * 100
            percentage = votes / total_votes * 100
            print(f"{option.text} pour {votes} ({percentage:.2f}% du total)")
    except ZeroDivisionError:
        print("Aucun vote n'a encore été enregistré pour ce sondage.")


def randomize_poll_winner():
    poll_id = int(input("Saisissez le sondage pour lequel vous souhaitez désigner un gagnant : "))
    poll = Poll.get(poll_id)
    _print_poll_options(poll.options)

    option_id = int(input("Saisissez l'option gagnante, nous choisirons un gagnant au hasard parmi les votants : "))
    votes = Option.get(option_id).votes
    winner = random.choice(votes)
    print(f"Le gagnant tiré au sort est {winner[0]}.")


MENU_OPTIONS = {
    "1": prompt_create_poll,
    "2": list_open_polls,
    "3": prompt_vote_poll,
    "4": show_poll_votes,
    "5": randomize_poll_winner
}


def menu():
    connection = pool.getconn()
    database.create_tables(connection)
    pool.putconn(connection)

    while (selection := input(MENU_PROMPT)) != "6":
        try:
            MENU_OPTIONS[selection]()
        except KeyError:
            print("Entrée invalide sélectionnée. Veuillez réessayer.")


menu()