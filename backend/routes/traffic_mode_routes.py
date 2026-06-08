"""
Traffic Mode Management Routes
APIs for switching between dataset simulation and real-time packet capture modes.
Both modes feed packets through the real IDS engine (signature + ML + anomaly)
and persist predictions/alerts to the database.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging
import threading
import time

from backend.services import get_unified_traffic_service, get_prediction_service
from backend.models import db

logger = logging.getLogger(__name__)

traffic_mode_bp = Blueprint('traffic_mode', __name__, url_prefix='/api/traffic')

# Background traffic thread reference
_traffic_thread = None
_traffic_running = False


# ── Mode info ────────────────────────────────────────────────────────────────

@traffic_mode_bp.route('/mode', methods=['GET'])
@jwt_required()
def get_traffic_mode():
    try:
        traffic_service = get_unified_traffic_service()
        status = traffic_service.get_status()
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"Error getting traffic mode: {str(e)}")
        return jsonify({'error': str(e)}), 500


@traffic_mode_bp.route('/mode/switch', methods=['POST'])
@jwt_required()
def switch_traffic_mode():
    try:
        data = request.get_json()
        mode = data.get('mode', '').lower()
        if not mode:
            return jsonify({'error': 'Mode parameter required'}), 400

        traffic_service = get_unified_traffic_service()
        result = traffic_service.switch_mode(mode)
        return jsonify(result), 200 if result['success'] else 400
    except Exception as e:
        logger.error(f"Error switching mode: {str(e)}")
        return jsonify({'error': str(e)}), 500


# ── Start / Stop ─────────────────────────────────────────────────────────────

@traffic_mode_bp.route('/start', methods=['POST'])
@jwt_required()
def start_traffic():
    """
    Start traffic generation/capture.
    - Dataset mode: reads packets from the CSV dataset, runs each through the
      real IDS engine (signature + ML + anomaly), saves predictions & alerts.
    - Real-time mode: captures live packets with Scapy, processes them through
      the IDS engine, saves predictions & alerts.
    """
    global _traffic_thread, _traffic_running
    try:
        user_id = int(get_jwt_identity())
        traffic_service = get_unified_traffic_service()

        # Prevent double-start
        if _traffic_running:
            return jsonify({
                'success': False,
                'error': 'Traffic generation already running'
            }), 400

        traffic_service.start_traffic()
        _traffic_running = True

        # Determine which mode we're in
        mode = traffic_service.get_status().get('current_mode', 'dataset_simulation')

        if mode == 'real_time_capture':
            # Real-time capture in background thread
            _traffic_thread = threading.Thread(
                target=_realtime_capture_loop,
                args=(user_id,),
                daemon=True
            )
            _traffic_thread.start()
            message = 'Real-time capture started — analyzing live network traffic'
        else:
            # Dataset simulation in background thread
            _traffic_thread = threading.Thread(
                target=_dataset_simulation_loop,
                args=(user_id,),
                daemon=True
            )
            _traffic_thread.start()
            message = 'Dataset simulation started — processing packets through IDS engine'

        return jsonify({
            'success': True,
            'current_mode': mode,
            'message': message,
        }), 200

    except Exception as e:
        _traffic_running = False
        logger.error(f"Error starting traffic: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500


@traffic_mode_bp.route('/stop', methods=['POST'])
@jwt_required()
def stop_traffic():
    global _traffic_running
    try:
        _traffic_running = False
        traffic_service = get_unified_traffic_service()
        result = traffic_service.stop_traffic()
        return jsonify(result), 200 if result['success'] else 400
    except Exception as e:
        logger.error(f"Error stopping traffic: {str(e)}")
        return jsonify({'error': str(e)}), 500


# ── Other endpoints ──────────────────────────────────────────────────────────

@traffic_mode_bp.route('/rate', methods=['POST'])
@jwt_required()
def set_simulation_rate():
    try:
        data = request.get_json()
        rate = data.get('rate', 10)
        if not isinstance(rate, int) or rate < 1 or rate > 1000:
            return jsonify({'error': 'Rate must be between 1 and 1000'}), 400

        traffic_service = get_unified_traffic_service()
        result = traffic_service.set_simulation_rate(rate)
        return jsonify(result), 200 if result['success'] else 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_mode_bp.route('/interface', methods=['POST'])
@jwt_required()
def configure_interface():
    try:
        data = request.get_json()
        interface = data.get('interface', '')
        if not interface:
            return jsonify({'error': 'Interface parameter required'}), 400
        traffic_service = get_unified_traffic_service()
        result = traffic_service.configure_interface(interface)
        return jsonify(result), 200 if result['success'] else 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@traffic_mode_bp.route('/status', methods=['GET'])
@jwt_required()
def get_traffic_status():
    try:
        traffic_service = get_unified_traffic_service()
        status = traffic_service.get_status()
        status['is_active'] = _traffic_running
        return jsonify(status), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ══════════════════════════════════════════════════════════════════════════════
# Background processing loops — these run packets through the REAL IDS engine
# ══════════════════════════════════════════════════════════════════════════════

def _dataset_simulation_loop(user_id: int):
    """Read packets from the dataset simulator, analyse each with the IDS
    engine, and persist predictions + alerts to the database."""
    global _traffic_running
    from backend.app import create_app

    app = create_app()
    with app.app_context():
        prediction_svc = get_prediction_service(user_id)
        traffic_service = get_unified_traffic_service()
        count = 0

        logger.info(f"[Dataset] Background loop started for user {user_id}")

        while _traffic_running:
            try:
                packet = traffic_service.get_next_packet()
                if packet is None:
                    time.sleep(0.2)
                    continue

                # Run through the full IDS pipeline
                result = prediction_svc.predict_packet(packet, user_id=user_id)
                count += 1

                if count % 10 == 0:
                    logger.info(f"[Dataset] Processed {count} packets")

                # Respect generation rate
                rate = traffic_service.dataset_sim.generation_rate
                time.sleep(1.0 / max(rate, 1))

            except Exception as e:
                logger.error(f"[Dataset] Error: {str(e)}")
                db.session.rollback()
                time.sleep(0.5)

        logger.info(f"[Dataset] Loop stopped after {count} packets")


def _realtime_capture_loop(user_id: int):
    """Capture real network packets with Scapy, analyse each with the IDS
    engine, and persist predictions + alerts to the database."""
    global _traffic_running
    from backend.app import create_app

    app = create_app()
    with app.app_context():
        prediction_svc = get_prediction_service(user_id)
        count = 0

        logger.info(f"[Realtime] Background loop started for user {user_id}")

        try:
            from scapy.all import sniff, IP, TCP, UDP, ICMP
            SCAPY_OK = True
        except ImportError:
            SCAPY_OK = False
            logger.error("[Realtime] Scapy not available")

        if not SCAPY_OK:
            _traffic_running = False
            return

        def _process(pkt):
            nonlocal count
            if not _traffic_running:
                return

            try:
                if not pkt.haslayer(IP):
                    return

                ip = pkt[IP]
                protocol = 'OTHER'
                src_port = 0
                dst_port = 0

                if pkt.haslayer(TCP):
                    protocol = 'TCP'
                    src_port = pkt[TCP].sport
                    dst_port = pkt[TCP].dport
                elif pkt.haslayer(UDP):
                    protocol = 'UDP'
                    src_port = pkt[UDP].sport
                    dst_port = pkt[UDP].dport
                elif pkt.haslayer(ICMP):
                    protocol = 'ICMP'

                packet_data = {
                    'src_ip': ip.src,
                    'dst_ip': ip.dst,
                    'src_port': src_port,
                    'dst_port': dst_port,
                    'protocol': protocol,
                    'packet_size': len(pkt),
                }

                result = prediction_svc.predict_packet(packet_data, user_id=user_id)
                count += 1

                if count % 20 == 0:
                    logger.info(f"[Realtime] Analysed {count} live packets")

            except Exception as e:
                logger.error(f"[Realtime] Packet error: {str(e)}")
                db.session.rollback()

        # Start sniffing — runs until _traffic_running is False
        try:
            sniff(
                prn=_process,
                store=False,
                stop_filter=lambda _: not _traffic_running,
                timeout=1,  # re-check every second
            )
            # sniff returns after timeout; keep re-calling while active
            while _traffic_running:
                sniff(
                    prn=_process,
                    store=False,
                    stop_filter=lambda _: not _traffic_running,
                    timeout=2,
                )
        except PermissionError:
            logger.error("[Realtime] Permission denied — run as Administrator for live capture")
        except Exception as e:
            logger.error(f"[Realtime] Capture error: {str(e)}")

        _traffic_running = False
        logger.info(f"[Realtime] Loop stopped after {count} packets")
