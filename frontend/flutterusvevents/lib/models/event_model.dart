class EventModel {
  final int id;
  final String titlu;
  final String descriere;
  final DateTime dataStart;
  final String modalitateParticipare;
  final String status;
  final int? limitaParticipanti;

  EventModel({
    required this.id, required this.titlu, required this.descriere,
    required this.dataStart, required this.modalitateParticipare,
    required this.status, this.limitaParticipanti,
  });

  factory EventModel.fromJson(Map<String, dynamic> json) {
    return EventModel(
      id: json['id'],
      titlu: json['titlu'],
      descriere: json['descriere'],
      dataStart: DateTime.parse(json['data_start']),
      modalitateParticipare: json['modalitate_participare'],
      status: json['status'],
      limitaParticipanti: json['limita_participanti'],
    );
  }
}