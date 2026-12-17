'use strict';
/*
 * BaseCar admin: เลือก "ชนิดรถ/เครื่องจักร" แล้วเติม "กลุ่มเครื่องจักร" เป็นกลุ่มเริ่มต้นของชนิดนั้น
 * - ค่าเริ่มต้นมาจาก data-type-defaults ของช่องกลุ่ม (BaseCarAdminForm ใส่ไว้)
 * - ไม่ทับค่าที่ผู้ใช้เลือกเอง: เติมเฉพาะตอนช่องกลุ่มว่าง หรือยังเป็นกลุ่มเริ่มต้นของชนิดเดิม
 * - ถ้าเว้นว่าง form.clean() ฝั่งเซิร์ฟเวอร์ก็ใส่กลุ่มเริ่มต้นให้เหมือนกัน สคริปต์นี้เป็นแค่ UX
 */
(function () {
    function init() {
        var $ = (window.django && window.django.jQuery) || window.jQuery;
        if (!$) { return; }

        var $type = $('#id_car_type');
        var $group = $('#id_machine_group');
        if (!$type.length || !$group.length) { return; }

        var defaults = {};
        try {
            defaults = JSON.parse($group.attr('data-type-defaults') || '{}');
        } catch (e) {
            return;
        }

        function defaultOf(typeId) {
            var id = defaults[String(typeId || '')];
            return id ? String(id) : '';
        }

        var previous = defaultOf($type.val());

        // ช่องชนิดรถเป็น autocomplete (select2) ซึ่งยิง jQuery change จึงต้องฟังผ่าน jQuery
        $type.on('change', function () {
            var next = defaultOf($type.val());
            var current = String($group.val() || '');
            if (next && (current === '' || current === previous)) {
                $group.val(next).trigger('change');
            }
            previous = next;
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
