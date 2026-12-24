# KingOfTheHillNames.py - the bots' names, from the game's own lists (Xml/Names)
#
# Team id -> pairs of (first names, family names); a bot gets both from one pair.

RUSSIAN = (
	( "Ilija", "Dima", "Lev", "Nikolaj", "Jurij", "Igor", "Walera", "Eduard", "Fedja", "Petja", "Pascha", "Gena", "Ewgenij",
		"Wladimir", "Wasilij", "Kornej", "Jakow", "Ivan", "David", "Maxim", "Boris", "Sacha", "Yerik", "Michael", "Gregori", "Konstantin" ),
	( "Philipov", "Zudilin", "Morosow", "Ivanov", "Smirnov", "Vasilev", "Petrov", "Kyznetsov", "Fedorov", "Mikhailov", "Sokolov",
		"Pavlov", "Semenov", "Stepanov", "Egorov", "Nikolaev", "Kozlov", "Popov", "Lebedev", "Yakovlev", "Grigorev", "Novikov",
		"Nikitin", "Dmitriev", "Kuzmin", "Zaitsev", "Zakharov", "Bogdanov", "Vorobev", "Belov", "Baranov", "Timofeev", "Efimov",
		"Kiselev", "Frolov", "Sorokin", "Golubev", "Polyakov", "Osipov", "Kovalev", "Tarasov", "Gerasimov", "Mironov", "Melnikov",
		"Zhuravlev", "Vlasov", "Titov", "Danilov", "Kovalenko", "Nazarov", "Karpov", "Denisov", "Gromov", "Fomin", "Ermakov", "Bykov",
		"Leonov", "Voronin", "Chernov", "Filatov", "Voronov", "Klimov", "Savin", "Nesterov", "Demidov", "Lobanov", "Lukin", "Yudin",
		"Akimov", "Suvorov", "Larionov", "Ushakov", "Petrenko", "Biryukov", "Ustinov" ) )

GERMAN = (
	( "Achim", "Bernhard", "Carsten", "Dieter", "Eckhard", "Fritz", "Sven", "Markus", "Marco", "Peter", "Tom", "Marc", "Benjamin",
		"Eugen", "Dirk", "Georg", "Kay", "Bernd", "Heinz", "Karl", "Bodo", "Wolfgang", "Volker", "Axel", "Vincent", "Adam", "Steffen",
		"Ruediger", "Norbert", "Otto", "Edgar", "Robert", "Frank", "Hubert", "August", "Patrick", "Paul", "Ingo", "Walter", "Gustav" ),
	( "Ackermann", "Bongen", "Christensen", "Dinghoff", "Eichel", "Feldhaus", "Weidemann", "Weber", "Schmidt", "Schaffrath", "Hotz",
		"Jacobi", "Prasse", "Dinkheller", "Olbertz", "Kurzer", "Heinks", "Rademacher", "Preuss", "Mueller", "Krueger", "Jansen",
		"Feddersen", "Scheer", "Denhardt", "Lenhard", "Steidle", "Brueggemann", "Franke", "Reinartz", "Dobbert", "Kachel", "Thiel",
		"Liebermann", "Boettger", "Buddrus", "Buchheim", "Goerdes", "Lehmann", "Benz", "Berger", "Tobler", "Bauer" ) )

ENGLISH = ( ( "Al", "Bob", "Chris", "David", "Eric", "Fred" ), ( "Ashcroft", "Bremer", "Cook", "Darington", "Eton", "Frankfurt" ) )
FRENCH = ( ( "Alain", "Claude", "Jean-Marc", "Maurice" ), ( "Roussel", "Cartier", "de Villepin", "de Gaule" ) )
SPANISH = ( ( "Pablo", "Pepe", "Jesus", "Juan" ), ( "Miguel", "Rosas", "Bilbao", "Cortez" ) )
JAPANESE = ( ( "Kazunori", "Mamoru", "Masamune", "Shoji", "Atsushi", "Shigeru", "Teruo" ),
	( "Oshii", "Kawamori", "Takeuchi", "Kawai", "Miyahara", "Watanabe" ) )

NAMES = { 1 : ( GERMAN, ), 2 : ( RUSSIAN, ), 3 : ( ENGLISH, FRENCH, SPANISH, JAPANESE ) }
